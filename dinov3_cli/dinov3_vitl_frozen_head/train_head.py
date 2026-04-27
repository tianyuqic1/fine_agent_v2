from __future__ import annotations

import argparse
from pathlib import Path

import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, TensorDataset

from modeling import FrozenBackboneWithHead, load_dinov3_vitl


def topk_accuracy(logits, targets, topk=(1, 5)):
    with torch.no_grad():
        maxk = max(topk)
        _, pred = logits.topk(maxk, 1, True, True)
        pred = pred.t()
        correct = pred.eq(targets.view(1, -1).expand_as(pred))
        out = []
        for k in topk:
            correct_k = correct[:k].reshape(-1).float().sum(0)
            out.append(float(correct_k.mul_(100.0 / targets.size(0))))
        return out


@torch.no_grad()
def evaluate(classifier, loader, loss_fn, device: str):
    classifier.eval()
    total_loss, n = 0.0, 0
    acc1_sum, acc5_sum = 0.0, 0.0
    for feats, labels in loader:
        feats = feats.to(device, non_blocking=True)
        labels = labels.to(device, non_blocking=True)
        logits = classifier(feats)
        loss = loss_fn(logits, labels)
        a1, a5 = topk_accuracy(logits, labels, topk=(1, 5))
        bsz = labels.size(0)
        total_loss += float(loss.item()) * bsz
        acc1_sum += a1 * bsz
        acc5_sum += a5 * bsz
        n += bsz
    return total_loss / max(n, 1), acc1_sum / max(n, 1), acc5_sum / max(n, 1)


def parse_args():
    p = argparse.ArgumentParser(description="Train classification head on frozen DINOv3 features")
    p.add_argument("--cache_path", type=str, required=True)
    p.add_argument("--output_dir", type=str, required=True)
    p.add_argument("--epochs", type=int, default=80)
    p.add_argument("--batch_size", type=int, default=512)
    p.add_argument("--optimizer", type=str, default="adamw", choices=["sgd", "adam", "adamw"])
    p.add_argument("--lr", type=float, default=1e-3)
    p.add_argument("--weight_decay", type=float, default=5e-4)
    p.add_argument("--device", type=str, default="cuda")
    return p.parse_args()


def main():
    args = parse_args()
    cache = torch.load(args.cache_path, map_location="cpu", weights_only=False)

    x_train = cache["x_train"].float()
    y_train = cache["y_train"].long()
    x_val = cache["x_val"].float()
    y_val = cache["y_val"].long()

    feature_dim = int(cache["feature_dim"])
    num_classes = int(cache["num_classes"])

    train_loader = DataLoader(
        TensorDataset(x_train, y_train),
        batch_size=args.batch_size,
        shuffle=True,
        num_workers=0,
        pin_memory=True,
    )
    val_loader = DataLoader(
        TensorDataset(x_val, y_val),
        batch_size=args.batch_size,
        shuffle=False,
        num_workers=0,
        pin_memory=True,
    )

    head = nn.Linear(feature_dim, num_classes).to(args.device)
    loss_fn = nn.CrossEntropyLoss()
    if args.optimizer == "sgd":
        optimizer = optim.SGD(head.parameters(), lr=args.lr, momentum=0.9, weight_decay=args.weight_decay)
    elif args.optimizer == "adam":
        optimizer = optim.Adam(head.parameters(), lr=args.lr, weight_decay=args.weight_decay)
    else:
        optimizer = optim.AdamW(head.parameters(), lr=args.lr, weight_decay=args.weight_decay)
    scheduler = optim.lr_scheduler.CosineAnnealingLR(optimizer, T_max=args.epochs, eta_min=1e-6)

    best_acc1 = 0.0
    best_epoch = -1
    best_head = None

    for epoch in range(1, args.epochs + 1):
        head.train()
        running_loss, n = 0.0, 0
        for feats, labels in train_loader:
            feats = feats.to(args.device, non_blocking=True)
            labels = labels.to(args.device, non_blocking=True)
            logits = head(feats)
            loss = loss_fn(logits, labels)
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            bsz = labels.size(0)
            running_loss += float(loss.item()) * bsz
            n += bsz

        scheduler.step()
        val_loss, val_acc1, val_acc5 = evaluate(head, val_loader, loss_fn=loss_fn, device=args.device)
        train_loss = running_loss / max(n, 1)
        print(
            f"Epoch {epoch:03d}/{args.epochs} | "
            f"train_loss={train_loss:.4f} | val_loss={val_loss:.4f} | "
            f"val_acc1={val_acc1:.2f}% | val_acc5={val_acc5:.2f}%"
        )
        if val_acc1 > best_acc1:
            best_acc1 = val_acc1
            best_epoch = epoch
            best_head = {k: v.detach().cpu().clone() for k, v in head.state_dict().items()}

    print(f"Best val Acc@1: {best_acc1:.2f}% at epoch {best_epoch}")

    bundle = load_dinov3_vitl(
        device="cpu",
        repo=cache["repo"],
        model_name=cache["model_name"],
        image_size=int(cache["image_size"]),
    )
    full_model = FrozenBackboneWithHead(
        backbone=bundle.model,
        feature_dim=feature_dim,
        num_classes=num_classes,
    )
    full_model.classifier.load_state_dict(best_head)
    full_model.eval()

    out_dir = Path(args.output_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    out_path = out_dir / "best_model.pth"
    torch.save(
        {
            "epoch": best_epoch,
            "best_acc1": best_acc1,
            "state_dict": full_model.state_dict(),
            "classifier_state_dict": best_head,
            "cache_path": str(args.cache_path),
            "repo": cache["repo"],
            "model_name": cache["model_name"],
            "image_size": int(cache["image_size"]),
            "num_classes": num_classes,
            "feature_dim": feature_dim,
            "class_to_idx": cache["class_to_idx"],
            "train_mode": "frozen_backbone_cached_features",
        },
        out_path,
    )
    print(f"Saved model checkpoint: {out_path}")


if __name__ == "__main__":
    main()


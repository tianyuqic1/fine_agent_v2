from __future__ import annotations

import argparse
from pathlib import Path

import torch
from tqdm import tqdm

from data_utils import build_imagefolder_loaders, build_transforms
from modeling import load_dinov3_vitl


@torch.no_grad()
def extract_split_features(backbone, loader, device: str):
    all_feats, all_labels = [], []
    for images, labels in tqdm(loader, ncols=100):
        images = images.to(device, non_blocking=True)
        labels = labels.to(device, non_blocking=True)
        feats = backbone(images)
        if isinstance(feats, (tuple, list)):
            feats = feats[0]
        if feats.ndim > 2:
            feats = feats[:, 0]
        all_feats.append(feats.cpu())
        all_labels.append(labels.cpu())
    return torch.cat(all_feats, dim=0), torch.cat(all_labels, dim=0)


def parse_args():
    p = argparse.ArgumentParser(description="Extract frozen DINOv3 ViT-L features to cache")
    p.add_argument("--data_root", type=str, required=True, help="ImageFolder root containing train/ and val/")
    p.add_argument("--cache_out", type=str, required=True, help="Output .pt path for cached features")
    p.add_argument("--device", type=str, default="cuda")
    p.add_argument("--batch_size", type=int, default=32)
    p.add_argument("--num_workers", type=int, default=8)
    p.add_argument("--repo", type=str, default="facebookresearch/dinov3")
    p.add_argument("--model_name", type=str, default="dinov3_vitl16")
    p.add_argument("--image_size", type=int, default=518)
    return p.parse_args()


def main():
    args = parse_args()
    bundle = load_dinov3_vitl(
        device=args.device,
        repo=args.repo,
        model_name=args.model_name,
        image_size=args.image_size,
    )
    train_tf, val_tf = build_transforms(
        image_size=bundle.image_size,
        mean=bundle.mean,
        std=bundle.std,
    )
    train_ds, val_ds, train_loader, val_loader = build_imagefolder_loaders(
        data_root=args.data_root,
        train_transform=train_tf,
        val_transform=val_tf,
        batch_size=args.batch_size,
        num_workers=args.num_workers,
    )

    print(f"Train samples: {len(train_ds)} | Val samples: {len(val_ds)}")
    print("Extract train features...")
    x_train, y_train = extract_split_features(bundle.model, train_loader, args.device)
    print("Extract val features...")
    x_val, y_val = extract_split_features(bundle.model, val_loader, args.device)

    payload = {
        "x_train": x_train,
        "y_train": y_train,
        "x_val": x_val,
        "y_val": y_val,
        "num_classes": len(train_ds.classes),
        "feature_dim": bundle.feature_dim,
        "class_to_idx": train_ds.class_to_idx,
        "repo": args.repo,
        "model_name": args.model_name,
        "image_size": bundle.image_size,
        "mean": bundle.mean,
        "std": bundle.std,
    }
    out_path = Path(args.cache_out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    torch.save(payload, out_path)
    print(f"Saved cache: {out_path}")


if __name__ == "__main__":
    main()


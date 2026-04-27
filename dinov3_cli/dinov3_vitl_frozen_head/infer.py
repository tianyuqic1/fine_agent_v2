from __future__ import annotations

import argparse

import torch
from PIL import Image
from torchvision import transforms

from modeling import FrozenBackboneWithHead, load_dinov3_vitl


def parse_args():
    p = argparse.ArgumentParser(description="Single-image inference for frozen DINOv3 + trained head")
    p.add_argument("--ckpt", type=str, required=True)
    p.add_argument("--image", type=str, required=True)
    p.add_argument("--device", type=str, default="cuda")
    return p.parse_args()


@torch.no_grad()
def main():
    args = parse_args()
    ckpt = torch.load(args.ckpt, map_location="cpu", weights_only=False)

    bundle = load_dinov3_vitl(
        device=args.device,
        repo=ckpt["repo"],
        model_name=ckpt["model_name"],
        image_size=int(ckpt["image_size"]),
    )
    model = FrozenBackboneWithHead(
        backbone=bundle.model,
        feature_dim=int(ckpt["feature_dim"]),
        num_classes=int(ckpt["num_classes"]),
    ).to(args.device)
    model.load_state_dict(ckpt["state_dict"], strict=False)
    model.eval()

    tf = transforms.Compose(
        [
            transforms.Resize(int(bundle.image_size * 1.12), interpolation=transforms.InterpolationMode.BICUBIC),
            transforms.CenterCrop(bundle.image_size),
            transforms.ToTensor(),
            transforms.Normalize(mean=bundle.mean, std=bundle.std),
        ]
    )
    image = Image.open(args.image).convert("RGB")
    x = tf(image).unsqueeze(0).to(args.device)
    logits = model(x)
    probs = torch.softmax(logits, dim=-1)[0]
    pred_idx = int(torch.argmax(probs).item())
    pred_prob = float(probs[pred_idx].item())

    idx_to_class = {v: k for k, v in ckpt["class_to_idx"].items()}
    pred_name = idx_to_class.get(pred_idx, str(pred_idx))
    print(f"pred_idx={pred_idx} pred_class={pred_name} prob={pred_prob:.4f}")


if __name__ == "__main__":
    main()


from __future__ import annotations

import argparse
import csv
from pathlib import Path
from typing import List

import torch
from PIL import Image
from torchvision import transforms
from tqdm import tqdm

from modeling import FrozenBackboneWithHead, load_dinov3_vitl


def parse_args():
    p = argparse.ArgumentParser(description="Batch inference for frozen DINOv3 + trained head")
    p.add_argument("--ckpt", type=str, required=True, help="Path to best_model.pth")
    p.add_argument("--input_dir", type=str, required=True, help="Directory containing images")
    p.add_argument("--output_csv", type=str, required=True, help="CSV output path")
    p.add_argument("--device", type=str, default="cuda")
    p.add_argument("--recursive", action="store_true", help="Recursively scan sub-directories")
    p.add_argument(
        "--extensions",
        type=str,
        default=".jpg,.jpeg,.png,.bmp,.webp",
        help="Comma-separated image extensions",
    )
    p.add_argument("--topk", type=int, default=1, help="Export top-k predictions for each image")
    return p.parse_args()


def collect_images(input_dir: Path, recursive: bool, extensions: List[str]) -> List[Path]:
    if recursive:
        paths = [p for p in input_dir.rglob("*") if p.is_file() and p.suffix.lower() in extensions]
    else:
        paths = [p for p in input_dir.iterdir() if p.is_file() and p.suffix.lower() in extensions]
    return sorted(paths)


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

    input_dir = Path(args.input_dir)
    extensions = [ext.strip().lower() for ext in args.extensions.split(",") if ext.strip()]
    image_paths = collect_images(input_dir=input_dir, recursive=args.recursive, extensions=extensions)
    if not image_paths:
        raise ValueError(f"No image files found in {input_dir}")

    idx_to_class = {v: k for k, v in ckpt["class_to_idx"].items()}
    topk = max(1, int(args.topk))
    topk = min(topk, int(ckpt["num_classes"]))

    rows = []
    for img_path in tqdm(image_paths, ncols=100):
        image = Image.open(img_path).convert("RGB")
        x = tf(image).unsqueeze(0).to(args.device)
        logits = model(x)
        probs = torch.softmax(logits, dim=-1)[0]
        values, indices = torch.topk(probs, k=topk, dim=-1)

        row = {"image_path": str(img_path)}
        for rank in range(topk):
            pred_idx = int(indices[rank].item())
            pred_prob = float(values[rank].item())
            pred_class = idx_to_class.get(pred_idx, str(pred_idx))
            row[f"top{rank + 1}_idx"] = pred_idx
            row[f"top{rank + 1}_class"] = pred_class
            row[f"top{rank + 1}_prob"] = pred_prob
        rows.append(row)

    out_path = Path(args.output_csv)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["image_path"]
    for rank in range(topk):
        fieldnames.extend(
            [f"top{rank + 1}_idx", f"top{rank + 1}_class", f"top{rank + 1}_prob"]
        )

    with out_path.open("w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Inference done. Images: {len(rows)}")
    print(f"Saved CSV: {out_path}")


if __name__ == "__main__":
    main()


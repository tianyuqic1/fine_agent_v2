from __future__ import annotations

from pathlib import Path
from typing import Tuple

from torch.utils.data import DataLoader
from torchvision import datasets, transforms


def build_transforms(
    image_size: int,
    mean: Tuple[float, float, float],
    std: Tuple[float, float, float],
):
    train_tf = transforms.Compose(
        [
            transforms.Resize(int(image_size * 1.12), interpolation=transforms.InterpolationMode.BICUBIC),
            transforms.RandomResizedCrop(image_size, scale=(0.7, 1.0), interpolation=transforms.InterpolationMode.BICUBIC),
            transforms.RandomHorizontalFlip(),
            transforms.ToTensor(),
            transforms.Normalize(mean=mean, std=std),
        ]
    )
    val_tf = transforms.Compose(
        [
            transforms.Resize(int(image_size * 1.12), interpolation=transforms.InterpolationMode.BICUBIC),
            transforms.CenterCrop(image_size),
            transforms.ToTensor(),
            transforms.Normalize(mean=mean, std=std),
        ]
    )
    return train_tf, val_tf


def build_imagefolder_loaders(
    data_root: str,
    train_transform,
    val_transform,
    batch_size: int,
    num_workers: int,
):
    train_root = Path(data_root) / "train"
    val_root = Path(data_root) / "val"
    if not train_root.exists() or not val_root.exists():
        raise ValueError(f"Expect ImageFolder layout with train/val under: {data_root}")

    train_ds = datasets.ImageFolder(str(train_root), transform=train_transform)
    val_ds = datasets.ImageFolder(str(val_root), transform=val_transform)

    train_loader = DataLoader(
        train_ds,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=True,
        drop_last=False,
    )
    val_loader = DataLoader(
        val_ds,
        batch_size=batch_size,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=True,
        drop_last=False,
    )
    return train_ds, val_ds, train_loader, val_loader


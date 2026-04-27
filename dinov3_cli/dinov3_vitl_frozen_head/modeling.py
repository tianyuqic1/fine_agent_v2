from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Tuple

import torch
import torch.nn as nn


@dataclass
class BackboneBundle:
    model: nn.Module
    feature_dim: int
    image_size: int
    mean: Tuple[float, float, float]
    std: Tuple[float, float, float]


class FrozenBackboneWithHead(nn.Module):
    """Frozen image encoder + trainable linear classifier head."""

    def __init__(self, backbone: nn.Module, feature_dim: int, num_classes: int) -> None:
        super().__init__()
        self.backbone = backbone
        self.classifier = nn.Linear(feature_dim, num_classes)

    @torch.no_grad()
    def extract_features(self, images: torch.Tensor) -> torch.Tensor:
        feats = self.backbone(images)
        if isinstance(feats, (tuple, list)):
            feats = feats[0]
        if feats.ndim > 2:
            feats = feats[:, 0]
        return feats

    def forward(self, images: torch.Tensor) -> torch.Tensor:
        feats = self.extract_features(images)
        return self.classifier(feats)


def load_dinov3_vitl(
    device: str = "cuda",
    repo: str = "facebookresearch/dinov3",
    model_name: str = "dinov3_vitl16",
    image_size: int = 518,
) -> BackboneBundle:
    """
    Load DINOv3 ViT-L from torch.hub and freeze all backbone parameters.
    """
    backbone = torch.hub.load(repo, model_name)
    backbone.eval().to(device)
    for p in backbone.parameters():
        p.requires_grad = False

    feature_dim = _infer_feature_dim(backbone, device=device, image_size=image_size)
    return BackboneBundle(
        model=backbone,
        feature_dim=feature_dim,
        image_size=image_size,
        mean=(0.485, 0.456, 0.406),
        std=(0.229, 0.224, 0.225),
    )


@torch.no_grad()
def _infer_feature_dim(backbone: nn.Module, device: str, image_size: int) -> int:
    dummy = torch.zeros(1, 3, image_size, image_size, device=device)
    out = backbone(dummy)
    if isinstance(out, (tuple, list)):
        out = out[0]
    if out.ndim > 2:
        out = out[:, 0]
    return int(out.shape[-1])


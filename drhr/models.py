"""Models trained from random initialisation (pretrained weights are refused).

* ``TimmClassifier``: any timm backbone (default FastViT-SA12) with a 4-logit cumulative ordinal head.
* ``LGZoomNet``: lesion-guided zoom network. A global branch sees a downsampled image and predicts a
  lesion-evidence (saliency) map; the top-K non-overlapping cells are cropped from the full-resolution
  image, encoded by a small local branch, pooled with gated attention MIL and fused with the global
  features. Related designs: Zoom-in-Net (MICCAI 2017) and GMIC (Medical Image Analysis 2021).

All models return a dict with ``logits`` of shape (B, 4): logit k models P(grade > k).
"""

from __future__ import annotations

from typing import Dict, Tuple

import timm
import torch
import torch.nn as nn
import torch.nn.functional as F

NUM_OUTPUTS = 4


def create_backbone(arch: str, img_size=None, **kwargs) -> nn.Module:
    if kwargs.pop("pretrained", False):
        raise ValueError("pretrained weights are not allowed in this project")
    attempts = []
    if img_size is not None:  # ViT-style models need the input size at construction time
        attempts.append({**kwargs, "img_size": img_size})
    attempts.append(kwargs)
    if "drop_path_rate" in kwargs:  # some architectures (e.g. RepViT) have no stochastic depth
        attempts.append({k: v for k, v in kwargs.items() if k != "drop_path_rate"})
    error = None
    for attempt in attempts:
        try:
            return timm.create_model(arch, pretrained=False, **attempt)
        except TypeError as err:
            error = err
    raise error


class TimmClassifier(nn.Module):
    def __init__(self, arch: str = "fastvit_sa12", num_outputs: int = NUM_OUTPUTS, drop_path: float = 0.1,
                 img_size=None):
        super().__init__()
        self.net = create_backbone(arch, img_size=img_size, num_classes=num_outputs, drop_path_rate=drop_path)
        self.channels_last = False

    def set_grad_checkpointing(self, enable: bool = True) -> None:
        self.net.set_grad_checkpointing(enable)

    def forward(self, x: torch.Tensor) -> Dict[str, torch.Tensor]:
        return {"logits": self.net(x)}


@torch.no_grad()
def pooled_width(net: nn.Module, size: int) -> int:
    """Width of the pooled output (num_features is wrong for models with a head conv, e.g. MobileNetV4)."""
    was_training = net.training
    net.eval()
    try:
        return int(net(torch.zeros(1, 3, size, size)).shape[-1])
    finally:
        net.train(was_training)


class LayerNorm2d(nn.LayerNorm):
    def forward(self, x: torch.Tensor) -> torch.Tensor:
        x = x.permute(0, 2, 3, 1)
        x = F.layer_norm(x, self.normalized_shape, self.weight, self.bias, self.eps)
        return x.permute(0, 3, 1, 2)


class GatedAttentionPool(nn.Module):
    """Gated attention MIL pooling (Ilse et al., 2018)."""

    def __init__(self, dim: int, hidden: int = 128):
        super().__init__()
        self.v = nn.Linear(dim, hidden)
        self.u = nn.Linear(dim, hidden)
        self.w = nn.Linear(hidden, 1)

    def forward(self, h: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor]:
        scores = self.w(torch.tanh(self.v(h)) * torch.sigmoid(self.u(h))).squeeze(-1)  # (B, K)
        attn = torch.softmax(scores.float(), dim=1)
        pooled = (attn.unsqueeze(-1) * h.float()).sum(dim=1)
        return pooled, attn


@torch.no_grad()
def topk_nms_cells(score: torch.Tensor, k: int, radius: int) -> torch.Tensor:
    """Greedy top-k cells of a (B, h, w) score map, suppressing a (2r+1)^2 window after each pick.

    Returns a (B, k, 2) long tensor of (row, col).
    """
    b, h, w = score.shape
    s = score.detach().float().contiguous().clone()
    picks = torch.zeros(b, k, 2, dtype=torch.long, device=score.device)
    rows = torch.arange(h, device=score.device).view(1, h, 1)
    cols = torch.arange(w, device=score.device).view(1, 1, w)
    lowest = torch.finfo(s.dtype).min
    for i in range(k):
        flat = s.reshape(b, -1).argmax(dim=1)
        r = torch.div(flat, w, rounding_mode="floor")
        c = flat - r * w
        picks[:, i, 0] = r
        picks[:, i, 1] = c
        near = ((rows - r.view(b, 1, 1)).abs() <= radius) & ((cols - c.view(b, 1, 1)).abs() <= radius)
        s = s.masked_fill(near, lowest)
    return picks


def crop_tiles(x: torch.Tensor, cells: torch.Tensor, cell_px: Tuple[float, float], tile: int,
               jitter: float = 0.0) -> Tuple[torch.Tensor, torch.Tensor]:
    """Crop (B*K, C, tile, tile) patches centred on grid cells. Returns tiles and top-left (y, x)."""
    b, _, h, w = x.shape
    if h < tile or w < tile:
        raise ValueError(f"tile size {tile} is larger than the input image {h}x{w}")
    cy = cells[..., 0].float() * cell_px[0] + cell_px[0] / 2.0
    cx = cells[..., 1].float() * cell_px[1] + cell_px[1] / 2.0
    if jitter > 0:
        cy = cy + torch.empty_like(cy).uniform_(-jitter, jitter)
        cx = cx + torch.empty_like(cx).uniform_(-jitter, jitter)
    y0 = (cy - tile / 2.0).round().long().clamp(0, h - tile)
    x0 = (cx - tile / 2.0).round().long().clamp(0, w - tile)
    y0_list, x0_list = y0.tolist(), x0.tolist()
    tiles = [
        x[i, :, y0_list[i][j]:y0_list[i][j] + tile, x0_list[i][j]:x0_list[i][j] + tile]
        for i in range(b)
        for j in range(len(y0_list[i]))
    ]
    return torch.stack(tiles, dim=0), torch.stack([y0, x0], dim=-1)


class LGZoomNet(nn.Module):
    def __init__(self, global_arch: str = "fastvit_sa12", local_arch: str = "fastvit_t8",
                 num_outputs: int = NUM_OUTPUTS, global_size: int = 512, tile_size: int = 224, num_tiles: int = 8,
                 drop_path: float = 0.1, select: str = "saliency", train_jitter: bool = True):
        super().__init__()
        if select not in ("saliency", "random"):
            raise ValueError("select must be 'saliency' or 'random'")
        self.global_size = int(global_size)
        self.tile_size = int(tile_size)
        self.num_tiles = int(num_tiles)
        self.select = select
        self.train_jitter = train_jitter
        self.channels_last = False

        self.global_net = create_backbone(global_arch, features_only=True, drop_path_rate=drop_path)
        reductions = list(self.global_net.feature_info.reduction())
        channels = list(self.global_net.feature_info.channels())
        self.sal_index = min(range(len(reductions)), key=lambda i: abs(reductions[i] - 16))
        self.global_index = len(reductions) - 1
        c_sal, c_glob = channels[self.sal_index], channels[self.global_index]
        self.sal_stride = reductions[self.sal_index]

        self.sal_head = nn.Sequential(LayerNorm2d(c_sal), nn.Conv2d(c_sal, 128, 1), nn.GELU(), nn.Conv2d(128, 1, 1))
        self.global_norm = nn.LayerNorm(c_glob)
        self.global_head = nn.Linear(c_glob, num_outputs)

        self.local_net = create_backbone(local_arch, num_classes=0, drop_path_rate=drop_path)
        d_local = pooled_width(self.local_net, self.tile_size)
        self.mil = GatedAttentionPool(d_local)
        self.local_head = nn.Linear(d_local, num_outputs)
        self.fusion_head = nn.Sequential(
            nn.Linear(c_glob + d_local, 256), nn.GELU(), nn.Dropout(0.2), nn.Linear(256, num_outputs)
        )

        grid = self.global_size // self.sal_stride
        if grid < 2:
            raise ValueError(f"global_size {global_size} is too small for a stride-{self.sal_stride} saliency map")

    def set_grad_checkpointing(self, enable: bool = True) -> None:
        for net in (self.global_net, self.local_net):
            fn = getattr(net, "set_grad_checkpointing", None)
            if fn is None:
                print(f"note: gradient checkpointing not available for {type(net).__name__}")
                continue
            try:
                fn(enable)
            except Exception as err:  # some timm feature wrappers do not support it
                print(f"note: gradient checkpointing not available for {type(net).__name__}: {err}")

    @staticmethod
    def _fov_bonus(x_lr: torch.Tensor, h: int, w: int) -> torch.Tensor:
        pooled = F.adaptive_avg_pool2d(x_lr.float().mean(dim=1, keepdim=True), (h, w))[:, 0]
        lo = pooled.amin(dim=(1, 2), keepdim=True)
        hi = pooled.amax(dim=(1, 2), keepdim=True)
        return ((pooled - lo) > 0.1 * (hi - lo)).float() * 10.0

    def forward(self, x: torch.Tensor) -> Dict[str, torch.Tensor]:
        b, _, h_img, w_img = x.shape
        if (h_img, w_img) != (self.global_size, self.global_size):
            x_lr = F.interpolate(x.float().contiguous(), size=(self.global_size, self.global_size), mode="bilinear",
                                 align_corners=False, antialias=True)
        else:
            x_lr = x
        if self.channels_last:
            x_lr = x_lr.contiguous(memory_format=torch.channels_last)
        feats = self.global_net(x_lr)
        sal = self.sal_head(feats[self.sal_index])  # (B, 1, h, w) lesion-evidence logits
        g = self.global_norm(feats[self.global_index].float().mean(dim=(2, 3)))
        global_logits = self.global_head(g)

        h, w = sal.shape[-2:]
        cell_px = (h_img / h, w_img / w)
        radius = max(1, int(round(self.tile_size / cell_px[0] / 2.0)))
        with torch.no_grad():
            if self.select == "random":
                score = torch.rand(b, h, w, device=x.device) + self._fov_bonus(x_lr, h, w)
            else:
                score = sal[:, 0]
            cells = topk_nms_cells(score, self.num_tiles, radius)
        jitter = cell_px[0] / 2.0 if (self.training and self.train_jitter) else 0.0
        tiles, tile_yx = crop_tiles(x, cells, cell_px, self.tile_size, jitter)
        if self.channels_last:
            tiles = tiles.contiguous(memory_format=torch.channels_last)
        local = self.local_net(tiles).reshape(b, self.num_tiles, -1)
        z, attn = self.mil(local)
        local_logits = self.local_head(z)
        logits = self.fusion_head(torch.cat([g, z], dim=1))
        return {
            "logits": logits,
            "aux_logits": {"global": global_logits, "local": local_logits},
            "saliency_logits": sal,
            "tile_yx": tile_yx,
            "tile_attn": attn,
        }


def build_model(spec: dict) -> nn.Module:
    kind = spec.get("kind", "timm")
    if kind == "timm":
        return TimmClassifier(spec["arch"], drop_path=spec.get("drop_path", 0.1), img_size=spec.get("img_size"))
    if kind == "lgzoom":
        return LGZoomNet(
            global_arch=spec["global_arch"],
            local_arch=spec["local_arch"],
            global_size=spec["global_size"],
            tile_size=spec["tile_size"],
            num_tiles=spec["num_tiles"],
            drop_path=spec.get("drop_path", 0.1),
            select=spec.get("select", "saliency"),
        )
    raise ValueError(f"unknown model kind: {kind}")

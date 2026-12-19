"""Losses: cumulative ordinal BCE and a multiple-instance loss for the saliency map."""

from __future__ import annotations

from typing import Dict, Tuple

import torch
import torch.nn.functional as F


def cumulative_targets(grades: torch.Tensor, num_outputs: int) -> torch.Tensor:
    """Grade g -> targets [g > 0, g > 1, ..., g > num_outputs - 1]."""
    thresholds = torch.arange(num_outputs, device=grades.device).view(1, -1)
    return (grades.view(-1, 1) > thresholds).float()


def ordinal_bce(logits: torch.Tensor, grades: torch.Tensor) -> torch.Tensor:
    targets = cumulative_targets(grades, logits.shape[1])
    return F.binary_cross_entropy_with_logits(logits.float(), targets)


def mil_saliency_loss(sal_logits: torch.Tensor, grades: torch.Tensor, top_frac: float = 0.02) -> torch.Tensor:
    """Mean of the top cells must say 'DR present' for grade >= 1 and 'absent' for grade 0."""
    s = sal_logits.float().flatten(1)
    k = max(1, int(round(top_frac * s.shape[1])))
    pooled = s.topk(k, dim=1).values.mean(dim=1)
    return F.binary_cross_entropy_with_logits(pooled, (grades > 0).float())


def compute_loss(out: Dict, grades: torch.Tensor, aux_weight: float = 0.5, sal_weight: float = 0.5,
                 sal_top_frac: float = 0.02) -> Tuple[torch.Tensor, Dict[str, float]]:
    parts = {"main": ordinal_bce(out["logits"], grades)}
    total = parts["main"]
    for name, logits in out.get("aux_logits", {}).items():
        parts[name] = ordinal_bce(logits, grades)
        total = total + aux_weight * parts[name]
    if "saliency_logits" in out:
        parts["saliency"] = mil_saliency_loss(out["saliency_logits"], grades, sal_top_frac)
        total = total + sal_weight * parts["saliency"]
    parts["total"] = total
    return total, {k: float(v.detach()) for k, v in parts.items()}

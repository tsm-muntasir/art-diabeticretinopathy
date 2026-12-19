"""Helpers shared by training and evaluation: AMP, data loaders, inference and cost estimates."""

from __future__ import annotations

import contextlib
from typing import Optional

import numpy as np
import torch
from torch.utils.data import DataLoader

from .data import worker_init_fn


def autocast_ctx(device: torch.device, enabled: bool):
    if not enabled:
        return contextlib.nullcontext()
    return torch.autocast(device_type=device.type, dtype=torch.float16)


def make_grad_scaler(enabled: bool):
    try:
        return torch.amp.GradScaler("cuda", enabled=enabled)
    except (AttributeError, TypeError):  # older torch
        return torch.cuda.amp.GradScaler(enabled=enabled)


def make_loader(dataset, batch_size: int, num_workers: int, sampler=None, drop_last: bool = False,
                persistent: bool = True) -> DataLoader:
    kwargs = dict(
        batch_size=batch_size,
        sampler=sampler,
        shuffle=False,
        num_workers=num_workers,
        pin_memory=torch.cuda.is_available(),
        drop_last=drop_last,
        worker_init_fn=worker_init_fn,
    )
    if num_workers > 0:
        kwargs.update(persistent_workers=persistent, prefetch_factor=2)
    return DataLoader(dataset, **kwargs)


@torch.no_grad()
def predict_logits(model: torch.nn.Module, loader: DataLoader, device: torch.device, amp: bool,
                   channels_last: bool, tta: str = "none") -> np.ndarray:
    model.eval()
    outs = []
    for x, _, _ in loader:
        x = x.to(device, non_blocking=True)
        if channels_last:
            x = x.contiguous(memory_format=torch.channels_last)
        with autocast_ctx(device, amp):
            logits = model(x)["logits"].float()
            if tta == "hflip":
                logits = 0.5 * (logits + model(torch.flip(x, dims=[3]))["logits"].float())
        outs.append(logits.cpu())
    return torch.cat(outs).numpy()


def count_params(model: torch.nn.Module) -> int:
    return sum(p.numel() for p in model.parameters())


def estimate_gmacs(model: torch.nn.Module, img_size: int, device: torch.device) -> Optional[float]:
    """Multiply-accumulates per image (GMACs, the unit most papers call 'FLOPs')."""
    try:
        from torch.utils.flop_counter import FlopCounterMode
    except ImportError:
        return None
    was_training = model.training
    model.eval()
    try:
        x = torch.zeros(1, 3, img_size, img_size, device=device)
        with torch.no_grad(), FlopCounterMode(display=False) as counter:
            model(x)
        return counter.get_total_flops() / 2e9
    except Exception as err:  # the counter does not support every op; cost is optional
        print(f"note: could not count FLOPs ({err})")
        return None
    finally:
        model.train(was_training)

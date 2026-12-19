"""Train a DR grading model from random initialisation (no pretrained weights).

The run directory keeps `last.pt` after every epoch. Re-running the same command resumes,
which is how long runs survive the 12-hour Kaggle/Colab session limit.

Examples
--------
# single-branch ConvNeXt V2-Nano at 512 px
python -m drhr.train --manifest manifests/eyepacs_split_512.csv --img-size 512 --out-dir runs/nano_512

# lesion-guided zoom network on 1024 px images
python -m drhr.train --manifest manifests/eyepacs_split_1024.csv --img-size 1024 --model lgzoom \
    --global-size 512 --tile-size 224 --num-tiles 8 --out-dir runs/lgzoom_1024
"""

from __future__ import annotations

import argparse
import math
import os
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from .common import append_jsonl, atomic_torch_save, default_workers, read_manifest, seed_everything, torch_load
from .common import write_json
from .data import FundusDataset, compute_norm_stats, make_balanced_sampler
from .engine import autocast_ctx, count_params, estimate_gmacs, make_grad_scaler, make_loader, predict_logits
from .losses import compute_loss
from .metrics import compute_metrics, predictions_frame
from .models import build_model


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--manifest", required=True, help="manifest with a split column (see drhr.split)")
    p.add_argument("--train-splits", nargs="+", default=["train"])
    p.add_argument("--val-splits", nargs="+", default=["val"])
    p.add_argument("--out-dir", required=True)

    g = p.add_argument_group("model")
    g.add_argument("--model", choices=["timm", "lgzoom"], default="timm")
    g.add_argument("--arch", default="convnextv2_nano", help="timm architecture name (random init)")
    g.add_argument("--img-size", type=int, default=512, help="input size fed to the model")
    g.add_argument("--drop-path", type=float, default=0.1)
    g.add_argument("--global-arch", default="convnextv2_nano", help="lgzoom: global branch")
    g.add_argument("--local-arch", default="convnextv2_pico", help="lgzoom: tile encoder")
    g.add_argument("--global-size", type=int, default=512, help="lgzoom: size of the downsampled global view")
    g.add_argument("--tile-size", type=int, default=224, help="lgzoom: tile size in input pixels")
    g.add_argument("--num-tiles", type=int, default=8, help="lgzoom: tiles per image")
    g.add_argument("--select", choices=["saliency", "random"], default="saliency", help="lgzoom: tile selection")
    g.add_argument("--aux-weight", type=float, default=0.5, help="lgzoom: weight of global/local auxiliary losses")
    g.add_argument("--sal-weight", type=float, default=0.5, help="lgzoom: weight of the saliency MIL loss")
    g.add_argument("--sal-top-frac", type=float, default=0.02, help="lgzoom: fraction of cells pooled by MIL loss")

    o = p.add_argument_group("optimisation")
    o.add_argument("--epochs", type=int, default=30)
    o.add_argument("--batch-size", type=int, default=32)
    o.add_argument("--accum-steps", type=int, default=1, help="gradient accumulation steps")
    o.add_argument("--lr", type=float, default=5e-4)
    o.add_argument("--min-lr-ratio", type=float, default=0.01)
    o.add_argument("--weight-decay", type=float, default=0.05)
    o.add_argument("--warmup-epochs", type=float, default=2.0)
    o.add_argument("--clip-grad", type=float, default=1.0)
    o.add_argument("--sampler-power", type=float, default=0.5, help="0 = natural class mix, 1 = fully balanced")
    o.add_argument("--no-augment", action="store_true", help="disable training augmentation (debugging/ablation)")

    r = p.add_argument_group("runtime")
    r.add_argument("--num-workers", type=int, default=default_workers())
    r.add_argument("--eval-batch-size", type=int, default=None)
    r.add_argument("--no-amp", action="store_true")
    r.add_argument("--no-channels-last", action="store_true")
    r.add_argument("--grad-ckpt", action="store_true", help="gradient checkpointing (saves memory at 768+ px)")
    r.add_argument("--select-metric", default="qwk", help="validation metric used to keep best.pt")
    r.add_argument("--seed", type=int, default=42)
    r.add_argument("--time-limit-hours", type=float, default=11.0, help="stop before the session limit; 0 = off")
    r.add_argument("--log-every", type=int, default=50)
    r.add_argument("--norm-samples", type=int, default=256)
    r.add_argument("--no-resume", action="store_true")
    r.add_argument("--limit-train", type=int, default=None, help="debug: subsample training images")
    r.add_argument("--limit-val", type=int, default=None, help="debug: subsample validation images")
    r.add_argument("--max-steps-per-epoch", type=int, default=None, help="debug: cap optimizer steps per epoch")
    return p


def model_spec_from_args(args) -> dict:
    if args.model == "timm":
        return {"kind": "timm", "arch": args.arch, "drop_path": args.drop_path, "img_size": args.img_size}
    return {
        "kind": "lgzoom",
        "global_arch": args.global_arch,
        "local_arch": args.local_arch,
        "global_size": args.global_size,
        "tile_size": args.tile_size,
        "num_tiles": args.num_tiles,
        "drop_path": args.drop_path,
        "select": args.select,
    }


def lr_at(step: int, base_lr: float, warmup: int, total: int, min_ratio: float) -> float:
    if step < warmup:
        return base_lr * (step + 1) / max(1, warmup)
    progress = min(1.0, (step - warmup) / max(1, total - warmup))
    return base_lr * (min_ratio + (1.0 - min_ratio) * 0.5 * (1.0 + math.cos(math.pi * progress)))


def _subsample(df: pd.DataFrame, n, seed: int) -> pd.DataFrame:
    if n is None or n >= len(df):
        return df
    return df.sample(n=n, random_state=seed).reset_index(drop=True)


def main(argv=None) -> None:
    args = build_parser().parse_args(argv)
    out_dir = Path(args.out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    session_start = time.time()
    seed_everything(args.seed)

    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    amp = device.type == "cuda" and not args.no_amp
    channels_last = device.type == "cuda" and not args.no_channels_last
    torch.backends.cudnn.benchmark = True
    if device.type != "cuda":
        print("warning: no GPU found, training on CPU (fine for the smoke test only)")

    train_df = _subsample(read_manifest(args.manifest, args.train_splits, require_split=True), args.limit_train,
                          args.seed)
    val_df = _subsample(read_manifest(args.manifest, args.val_splits, require_split=True), args.limit_val, args.seed)
    shared = set(train_df["patient_id"]) & set(val_df["patient_id"])
    if shared:
        raise ValueError(f"{len(shared)} patients are in both the training and validation splits")
    print(f"train: {len(train_df)} images {train_df['grade'].value_counts().sort_index().to_dict()}")
    print(f"val:   {len(val_df)} images {val_df['grade'].value_counts().sort_index().to_dict()}")

    last_path, best_path = out_dir / "last.pt", out_dir / "best.pt"
    state = None
    if last_path.exists() and not args.no_resume:
        state = torch_load(last_path)
        print(f"resuming from {last_path}: {state['epoch'] + 1} epochs already done")
    if state is not None:
        spec, norm, img_size = state["model_spec"], state["norm"], int(state["img_size"])
        if spec != model_spec_from_args(args) or img_size != args.img_size:
            print("warning: command-line model settings differ from the checkpoint; using the checkpoint's")
    else:
        spec, img_size = model_spec_from_args(args), args.img_size
        mean, std = compute_norm_stats(train_df["path"].tolist(), img_size, args.norm_samples, args.seed)
        norm = {"mean": mean, "std": std}
    print(f"normalisation mean={np.round(norm['mean'], 4).tolist()} std={np.round(norm['std'], 4).tolist()}")

    train_ds = FundusDataset(train_df, img_size, norm["mean"], norm["std"], train=not args.no_augment, seed=args.seed)
    val_ds = FundusDataset(val_df, img_size, norm["mean"], norm["std"], train=False)
    resume_epoch = state["epoch"] + 1 if state is not None else 0
    sampler = make_balanced_sampler(train_df["grade"].to_numpy(), args.sampler_power, seed=args.seed + resume_epoch)
    train_loader = make_loader(train_ds, args.batch_size, args.num_workers, sampler=sampler, drop_last=True)
    val_loader = make_loader(val_ds, args.eval_batch_size or args.batch_size, args.num_workers)
    if len(train_loader) == 0:
        raise ValueError("the training set is smaller than one batch; lower --batch-size")

    model = build_model(spec).to(device)
    if state is not None:
        model.load_state_dict(state["model"])
    if args.grad_ckpt:
        model.set_grad_checkpointing(True)
    if channels_last:
        model = model.to(memory_format=torch.channels_last)
    model.channels_last = channels_last
    n_params = count_params(model)
    gmacs = estimate_gmacs(model, img_size, device)
    cost = f"{gmacs:.1f} GMACs/image" if gmacs is not None else "GMACs unavailable"
    print(f"model {spec} | {n_params / 1e6:.2f} M parameters | {cost} | amp={amp} channels_last={channels_last}")

    from timm.optim import create_optimizer_v2  # excludes norm/bias parameters from weight decay

    optimizer = create_optimizer_v2(model, opt="adamw", lr=args.lr, weight_decay=args.weight_decay)
    scaler = make_grad_scaler(amp)
    start_epoch, global_step, best = 0, 0, -math.inf
    if state is not None:
        optimizer.load_state_dict(state["optimizer"])
        scaler.load_state_dict(state["scaler"])
        start_epoch, global_step, best = resume_epoch, int(state["global_step"]), float(state["best"])
        del state

    micro_per_epoch = len(train_loader)
    if args.max_steps_per_epoch:
        micro_per_epoch = min(micro_per_epoch, args.max_steps_per_epoch * args.accum_steps)
    steps_per_epoch = max(1, micro_per_epoch // args.accum_steps)
    total_steps = steps_per_epoch * args.epochs
    warmup_steps = int(round(args.warmup_epochs * steps_per_epoch))

    config = {**vars(args), "model_spec": spec, "norm": norm, "params": n_params, "gmacs": gmacs,
              "device": torch.cuda.get_device_name(0) if device.type == "cuda" else "cpu"}
    write_json(config, out_dir / "config.json")
    history_path, log_path = out_dir / "history.csv", out_dir / "log.jsonl"

    last_epoch_seconds = 0.0
    for epoch in range(start_epoch, args.epochs):
        elapsed = time.time() - session_start
        if args.time_limit_hours and (elapsed + 1.1 * last_epoch_seconds) / 3600 > args.time_limit_hours:
            print("stopping early to stay inside --time-limit-hours; run the same command again to resume")
            break
        t_epoch = time.time()
        model.train()
        optimizer.zero_grad(set_to_none=True)
        loss_sum, n_loss, bad_losses = 0.0, 0, 0
        t_log, seen_log = time.time(), 0
        lr = lr_at(global_step, args.lr, warmup_steps, total_steps, args.min_lr_ratio)
        for i, (x, y, _) in enumerate(train_loader):
            if i >= micro_per_epoch:
                break
            x = x.to(device, non_blocking=True)
            y = y.to(device, non_blocking=True)
            if channels_last:
                x = x.contiguous(memory_format=torch.channels_last)
            with autocast_ctx(device, amp):
                out = model(x)
            loss, parts = compute_loss(out, y, args.aux_weight, args.sal_weight, args.sal_top_frac)
            if not math.isfinite(parts["total"]):
                bad_losses += 1
                if bad_losses > 20:
                    raise FloatingPointError(f"more than 20 non-finite losses in epoch {epoch + 1}; lower --lr")
                optimizer.zero_grad(set_to_none=True)
                continue
            scaler.scale(loss / args.accum_steps).backward()
            loss_sum += parts["total"]
            n_loss += 1
            seen_log += x.shape[0]
            if (i + 1) % args.accum_steps == 0:
                lr = lr_at(global_step, args.lr, warmup_steps, total_steps, args.min_lr_ratio)
                for group in optimizer.param_groups:
                    group["lr"] = lr
                if args.clip_grad > 0:
                    scaler.unscale_(optimizer)
                    torch.nn.utils.clip_grad_norm_(model.parameters(), args.clip_grad)
                scaler.step(optimizer)
                scaler.update()
                optimizer.zero_grad(set_to_none=True)
                global_step += 1
            if args.log_every and (i + 1) % args.log_every == 0:
                speed = seen_log / max(1e-9, time.time() - t_log)
                print(f"epoch {epoch + 1} batch {i + 1}/{micro_per_epoch} loss {loss_sum / max(1, n_loss):.4f} "
                      f"lr {lr:.2e} {speed:.1f} img/s", flush=True)
                t_log, seen_log = time.time(), 0

        val_logits = predict_logits(model, val_loader, device, amp, channels_last)
        val_pred = predictions_frame(val_df, val_logits)
        vm = compute_metrics(val_pred)
        score = vm.get(args.select_metric, float("nan"))
        if not best_path.exists() or (math.isfinite(score) and score > best):
            if math.isfinite(score):
                best = score
            atomic_torch_save({"model": model.state_dict(), "model_spec": spec, "norm": norm, "img_size": img_size,
                               "epoch": epoch, "val_metrics": vm, "select_metric": args.select_metric}, best_path)
            val_pred.to_csv(out_dir / "val_predictions_best.csv", index=False)
        atomic_torch_save({"model": model.state_dict(), "optimizer": optimizer.state_dict(),
                           "scaler": scaler.state_dict(), "epoch": epoch, "global_step": global_step, "best": best,
                           "model_spec": spec, "norm": norm, "img_size": img_size}, last_path)

        last_epoch_seconds = time.time() - t_epoch
        row = {"epoch": epoch + 1, "train_loss": loss_sum / max(1, n_loss), "lr": lr,
               "minutes": last_epoch_seconds / 60.0, "skipped_batches": bad_losses,
               **{f"val_{k}": v for k, v in vm.items()}}
        append_jsonl(row, log_path)
        pd.DataFrame([row]).to_csv(history_path, mode="a", header=not history_path.exists(), index=False)
        print(f"epoch {epoch + 1}/{args.epochs} done in {last_epoch_seconds / 60:.1f} min | "
              f"loss {row['train_loss']:.4f} | val qwk {vm['qwk']:.4f} any-DR AUC {vm['any_dr_auc']:.4f} "
              f"mild AUC {vm['mild_vs_none_auc']:.4f} referable AUC {vm['referable_auc']:.4f} | "
              f"best {args.select_metric} {best:.4f}", flush=True)

    print(f"finished. best.pt and last.pt are in {os.path.abspath(out_dir)}")


if __name__ == "__main__":
    main()

"""Crop the circular field of view, pad to a square and cache JPEGs at several sizes.

Run once per dataset; training then reads the small cached files instead of the originals.
Already-cached files are skipped, so an interrupted run can simply be restarted.

Each sized manifest gets a ``native_px`` column: the side of the field-of-view square in the
original image. If ``native_px`` is smaller than the cache size, that image was upsampled and
carries no extra detail at that size. The resolution study must report this per dataset.

Example
-------
python -m drhr.preprocess --manifest manifests/eyepacs_split.csv --cache-root /kaggle/working/cache \
    --sizes 256 512 768 1024
# writes manifests/eyepacs_split_256.csv, ..._1024.csv whose `path` column points to the cache
"""

from __future__ import annotations

import argparse
import math
import os
import re
import sys
import time
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
from typing import Dict, List, Optional, Sequence, Tuple

import cv2
import numpy as np
import pandas as pd

from .common import default_workers

IMG_EXTS = {".jpg", ".jpeg", ".png", ".tif", ".tiff", ".bmp"}


def _init_worker() -> None:
    cv2.setNumThreads(1)


def fov_box(img: np.ndarray, threshold: int = 15) -> Tuple[int, int, int, int]:
    """(y0, y1, x0, x1) bounding box of the largest bright region (the fundus)."""
    h, w = img.shape[:2]
    brightest = img.max(axis=2)
    scale = 256.0 / max(h, w)
    small = cv2.resize(brightest, (max(1, int(w * scale)), max(1, int(h * scale))), interpolation=cv2.INTER_AREA)
    mask = (small > threshold).astype(np.uint8)
    n, _, stats, _ = cv2.connectedComponentsWithStats(mask, connectivity=8)
    if n > 1:
        k = 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))
        if stats[k, cv2.CC_STAT_AREA] >= 0.05 * mask.size:
            left, top = stats[k, cv2.CC_STAT_LEFT], stats[k, cv2.CC_STAT_TOP]
            width, height = stats[k, cv2.CC_STAT_WIDTH], stats[k, cv2.CC_STAT_HEIGHT]
            x0 = max(0, int(math.floor(left / scale)))
            y0 = max(0, int(math.floor(top / scale)))
            x1 = min(w, int(math.ceil((left + width) / scale)))
            y1 = min(h, int(math.ceil((top + height) / scale)))
            return y0, y1, x0, x1
    return 0, h, 0, w


def crop_fov_square(img: np.ndarray, threshold: int = 15) -> np.ndarray:
    """Crop to the field of view and pad with black to a centred square."""
    y0, y1, x0, x1 = fov_box(img, threshold)
    crop = img[y0:y1, x0:x1]
    ch, cw = crop.shape[:2]
    side = max(ch, cw)
    out = np.zeros((side, side, 3), dtype=img.dtype)
    oy, ox = (side - ch) // 2, (side - cw) // 2
    out[oy:oy + ch, ox:ox + cw] = crop
    return out


def native_side(src: str) -> int:
    """Approximate field-of-view side of an original image (decoded at 1/4 scale for speed)."""
    small = cv2.imread(src, cv2.IMREAD_REDUCED_COLOR_4)
    if small is None:
        return 0
    y0, y1, x0, x1 = fov_box(small)
    return 4 * max(y1 - y0, x1 - x0)


def cache_name(image_id: str) -> str:
    stem, ext = os.path.splitext(str(image_id))
    base = stem if ext.lower() in IMG_EXTS else str(image_id)
    return re.sub(r"[^\w.-]", "_", base) + ".jpg"


Task = Tuple[int, str, Dict[int, str], int, bool]


def _process(task: Task) -> Tuple[int, Optional[str], int]:
    """Returns (row, error or None, native field-of-view side in pixels)."""
    row, src, outs, quality, overwrite = task
    if not overwrite and all(os.path.exists(p) for p in outs.values()):
        return row, None, native_side(src)
    img = cv2.imread(src, cv2.IMREAD_COLOR)
    if img is None:
        return row, f"unreadable: {src}", 0
    square = crop_fov_square(img)
    for size, dst in outs.items():
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        interp = cv2.INTER_AREA if square.shape[0] > size else cv2.INTER_CUBIC
        resized = cv2.resize(square, (size, size), interpolation=interp)
        tmp = dst + ".tmp.jpg"
        if not cv2.imwrite(tmp, resized, [cv2.IMWRITE_JPEG_QUALITY, quality]):
            return row, f"write failed: {dst}", square.shape[0]
        os.replace(tmp, dst)
    return row, None, square.shape[0]


def resolution_report(native: pd.Series, sizes: Sequence[int], name: str) -> None:
    valid = native[native > 0]
    if valid.empty:
        return
    q = valid.quantile([0.05, 0.5, 0.95]).round().astype(int).tolist()
    print(f"{name}: native field-of-view side in pixels: 5th pct {q[0]}, median {q[1]}, 95th pct {q[2]}")
    for size in sizes:
        frac = float((valid < 0.95 * size).mean())
        flag = "  <-- WARNING: most of these images are upsampled" if frac > 0.5 else (
            "  <-- note: many images upsampled" if frac > 0.1 else "")
        print(f"  {size:>5} px cache: {100 * frac:5.1f}% of images upsampled{flag}")


def cache_manifest(manifest: str, cache_root: str, sizes: Sequence[int], out_dir: Optional[str] = None,
                   workers: int = 4, quality: int = 95, overwrite: bool = False) -> List[str]:
    df = pd.read_csv(manifest, dtype={"image_id": str, "patient_id": str})
    tasks: List[Task] = []
    for i, r in enumerate(df.itertuples(index=False)):
        outs = {s: os.path.join(cache_root, str(r.dataset), str(s), cache_name(r.image_id)) for s in sizes}
        tasks.append((i, str(r.path), outs, quality, overwrite))

    failures: Dict[int, str] = {}
    native = np.zeros(len(df), dtype=np.int64)
    start = time.time()

    def record(done: int, result) -> None:
        row, err, side = result
        native[row] = side
        if err:
            failures[row] = err
        if done % 1000 == 0 or done == len(tasks):
            rate = done / max(1e-9, time.time() - start)
            print(f"  {done}/{len(tasks)} images ({rate:.1f}/s)", flush=True)

    if workers > 0:
        with ProcessPoolExecutor(max_workers=workers, initializer=_init_worker) as pool:
            for done, result in enumerate(pool.map(_process, tasks, chunksize=16), 1):
                record(done, result)
    else:
        for done, task in enumerate(tasks, 1):
            record(done, _process(task))

    if failures:
        print(f"warning: {len(failures)} images failed; see the *_failed.csv file", file=sys.stderr)
    out_dir = out_dir or os.path.dirname(os.path.abspath(manifest))
    stem = Path(manifest).stem
    written = []
    ok = ~df.index.isin(list(failures))
    for size in sizes:
        sized = df[ok].copy()
        sized["path"] = [tasks[i][2][size] for i in sized.index]
        sized["native_px"] = native[sized.index]
        dst = os.path.join(out_dir, f"{stem}_{size}.csv")
        sized.to_csv(dst, index=False)
        written.append(dst)
        print(f"wrote {dst} ({len(sized)} images)")
    resolution_report(pd.Series(native[ok]), sizes, stem)
    if failures:
        fail_df = df.loc[list(failures)].assign(error=[failures[i] for i in failures])
        fail_df.to_csv(os.path.join(out_dir, f"{stem}_failed.csv"), index=False)
    return written


def main(argv=None) -> None:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--manifest", required=True)
    parser.add_argument("--cache-root", required=True, help="writable folder for cached images")
    parser.add_argument("--sizes", type=int, nargs="+", default=[256, 512, 768, 1024])
    parser.add_argument("--out-dir", default=None, help="where to write the sized manifests (default: next to input)")
    parser.add_argument("--workers", type=int, default=default_workers())
    parser.add_argument("--quality", type=int, default=95, help="JPEG quality of cached files")
    parser.add_argument("--overwrite", action="store_true")
    args = parser.parse_args(argv)
    cache_manifest(args.manifest, args.cache_root, sorted(set(args.sizes)), args.out_dir, args.workers,
                   args.quality, args.overwrite)


if __name__ == "__main__":
    main()

"""Generate notebooks/kaggle_pilot.ipynb (run: python tools/make_notebook.py)."""

import json
from pathlib import Path

CELLS = [
    ("md", """# DR high-resolution pilot (Kaggle)

Settings before you start: **Accelerator → GPU T4 x2**, **Internet → on**.
Add the datasets as inputs (EyePACS 2015, Messidor-2 + adjudicated grades, APTOS 2019; optional IDRiD, DDR).

Order: smoke test → manifests → cache → Stage 0 (learning rate) → Stage 1 (resolution study) → evaluation →
go/no-go comparison. All models are trained from scratch."""),
    ("code", """!nvidia-smi
!pip install -q timm
import torch, timm
print(torch.__version__, timm.__version__, torch.cuda.device_count(), "GPUs")"""),
    ("md", """## Get the code
Clones the project from GitHub (needs Internet on)."""),
    ("code", """%cd /kaggle/working
!git clone https://github.com/tsm-muntasir/art-diabeticretinopathy.git
%cd /kaggle/working/art-diabeticretinopathy"""),
    ("md", """## Smoke test (must print SMOKE TEST PASSED)"""),
    ("code", """!python -m drhr.smoke --workdir /tmp/drhr_smoke
!python -m pytest -q"""),
    ("md", """## Paths to your inputs
Edit these after adding the datasets (use the file browser on the right to copy paths)."""),
    ("code", """EYEPACS_LABELS = "/kaggle/input/EDIT_ME/trainLabels.csv"
EYEPACS_IMAGES = "/kaggle/input/EDIT_ME/train"
MESSIDOR_LABELS = "/kaggle/input/EDIT_ME/messidor_data.csv"
MESSIDOR_IMAGES = "/kaggle/input/EDIT_ME/messidor-2"
APTOS_LABELS = "/kaggle/input/aptos2019-blindness-detection/train.csv"
APTOS_IMAGES = "/kaggle/input/aptos2019-blindness-detection/train_images"
CACHE = "/kaggle/working/cache"
SIZES = "256 512 768 1024\""""),
    ("code", """!python -m drhr.manifest eyepacs --labels "{EYEPACS_LABELS}" --images "{EYEPACS_IMAGES}" --out manifests/eyepacs.csv
!python -m drhr.manifest messidor2 --labels "{MESSIDOR_LABELS}" --images "{MESSIDOR_IMAGES}" --out manifests/messidor2.csv
!python -m drhr.manifest aptos --labels "{APTOS_LABELS}" --images "{APTOS_IMAGES}" --out manifests/aptos.csv
!python -m drhr.split --manifest manifests/eyepacs.csv --out manifests/eyepacs_split.csv"""),
    ("md", """## Cache images (slow, run once)
Afterwards use **Save Version** so `/kaggle/working/cache` and `manifests/` become a dataset you can attach later
(then point the manifests' paths at the new input location, or re-run preprocess there; cached files are skipped)."""),
    ("code", """!python -m drhr.preprocess --manifest manifests/eyepacs_split.csv --cache-root {CACHE} --sizes {SIZES}
!python -m drhr.preprocess --manifest manifests/messidor2.csv --cache-root {CACHE} --sizes {SIZES}
!python -m drhr.preprocess --manifest manifests/aptos.csv --cache-root {CACHE} --sizes {SIZES}"""),
    ("md", """## Stage 0: learning-rate check at 256 px (two GPUs in parallel)"""),
    ("code", """!mkdir -p runs
!CUDA_VISIBLE_DEVICES=0 nohup python -m drhr.train --manifest manifests/eyepacs_split_256.csv --img-size 256 \\
    --epochs 15 --lr 5e-4 --out-dir runs/lr_5e-4_256 > runs/lr_5e-4_256.log 2>&1 &
!CUDA_VISIBLE_DEVICES=1 nohup python -m drhr.train --manifest manifests/eyepacs_split_256.csv --img-size 256 \\
    --epochs 15 --lr 1e-3 --out-dir runs/lr_1e-3_256 > runs/lr_1e-3_256.log 2>&1 &"""),
    ("code", """# re-run this cell to watch progress
!tail -n 3 runs/*.log"""),
    ("md", """## Stage 1: resolution study (ConvNeXt V2-Nano from scratch)
Set `LR` to the best value from Stage 0. Re-running a command resumes from `last.pt`."""),
    ("code", """LR = "5e-4"
!CUDA_VISIBLE_DEVICES=0 nohup python -m drhr.train --manifest manifests/eyepacs_split_256.csv --img-size 256 \\
    --lr {LR} --out-dir runs/nano_256 > runs/nano_256.log 2>&1 &
!CUDA_VISIBLE_DEVICES=1 nohup python -m drhr.train --manifest manifests/eyepacs_split_512.csv --img-size 512 \\
    --lr {LR} --out-dir runs/nano_512 > runs/nano_512.log 2>&1 &"""),
    ("code", """# 768 px: smaller batches with accumulation and gradient checkpointing
!CUDA_VISIBLE_DEVICES=0 nohup python -m drhr.train --manifest manifests/eyepacs_split_768.csv --img-size 768 \\
    --batch-size 16 --accum-steps 2 --grad-ckpt --lr {LR} --out-dir runs/nano_768 > runs/nano_768.log 2>&1 &"""),
    ("md", """## Evaluate (internal test split + external datasets)"""),
    ("code", """for size in (256, 512, 768):
    run = f"runs/nano_{size}"
    !python -m drhr.evaluate --checkpoint {run}/best.pt --splits test --out-dir {run}/eval \\
        --manifests manifests/eyepacs_split_{size}.csv manifests/messidor2_{size}.csv manifests/aptos_{size}.csv"""),
    ("md", """## Go / no-go for H1
Positive `diff_a_minus_b` for `mild_vs_none_auc` with a CI above 0 means higher resolution helps mild DR."""),
    ("code", """!python -m drhr.compare --a runs/nano_768/eval/pred_messidor2_768.csv --b runs/nano_256/eval/pred_messidor2_256.csv
!python -m drhr.compare --a runs/nano_768/eval/pred_eyepacs_split_768_test.csv --b runs/nano_256/eval/pred_eyepacs_split_256_test.csv"""),
    ("md", """## Stage 2: LG-Zoom on 1024 px images"""),
    ("code", """!CUDA_VISIBLE_DEVICES=0 nohup python -m drhr.train --manifest manifests/eyepacs_split_1024.csv --img-size 1024 \\
    --model lgzoom --global-size 512 --tile-size 224 --num-tiles 8 --batch-size 16 --accum-steps 2 \\
    --lr {LR} --out-dir runs/lgzoom_1024 > runs/lgzoom_1024.log 2>&1 &"""),
]


def to_lines(text: str):
    lines = text.split("\n")
    return [line + "\n" for line in lines[:-1]] + [lines[-1]]


def main() -> None:
    cells = []
    for kind, text in CELLS:
        if kind == "md":
            cells.append({"cell_type": "markdown", "metadata": {}, "source": to_lines(text)})
        else:
            cells.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                          "source": to_lines(text)})
    nb = {
        "cells": cells,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }
    out = Path(__file__).resolve().parent.parent / "notebooks" / "kaggle_pilot.ipynb"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(nb, indent=1))
    print(f"wrote {out} ({len(cells)} cells)")


if __name__ == "__main__":
    main()

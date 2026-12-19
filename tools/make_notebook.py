"""Generate the Kaggle notebooks in notebooks/ (run: python tools/make_notebook.py)."""

import json
from pathlib import Path

SETUP = """import os, subprocess, sys
REPO_URL = "https://github.com/tsm-muntasir/art-diabeticretinopathy.git"
REPO = "/kaggle/working/art-diabeticretinopathy"
if not os.path.exists(REPO):
    subprocess.run(["git", "clone", "-q", REPO_URL, REPO], check=True)
else:
    subprocess.run(["git", "-C", REPO, "pull", "-q"], check=True)
os.chdir(REPO)
sys.path.insert(0, REPO)
!pip install -q timm
!git log --oneline -1
!nvidia-smi --query-gpu=name,memory.total --format=csv
import torch, timm
print("torch", torch.__version__, "| timm", timm.__version__, "|", torch.cuda.device_count(), "GPU(s)")"""

PREPARE = [
    ("md", """# 01 · Prepare data (run once)

**Settings (right panel):** Accelerator **GPU T4 x2** (only needed for the GPU smoke test), Internet **on**
(needs a phone-verified Kaggle account).

**Add inputs (Add Input → search):**
1. An EyePACS 2015 copy with `trainLabels*.csv`, for example *Diabetic Retinopathy (resized)*. Prefer a copy
   whose images are at least 1024 px across the retina; the report below checks this.
2. Messidor-2 images with the adjudicated grades file `messidor_data.csv`.
3. The APTOS 2019 competition data (open the competition page and accept the rules first).

**Run it with Save Version → Save & Run All (Commit)** so that `/kaggle/working/data` is kept as this notebook's
output. Expect 1–2 hours, mostly image caching. Then open `02_train`."""),
    ("code", SETUP),
    ("md", """## 1. Check the code on this GPU
The smoke test runs every step on synthetic images (must print `SMOKE TEST PASSED`). The sanity check trains two
small models on synthetic images and must print `SANITY CHECK PASSED`."""),
    ("code", """!python -m drhr.smoke --workdir /tmp/drhr_smoke
!python -m drhr.sanity --workdir /tmp/drhr_sanity"""),
    ("md", """## 2. Find the inputs
Check the selected paths. Override any wrong one, for example
`INPUTS["eyepacs_images"] = "/kaggle/input/<dataset>/<folder>"`. IDRiD and DDR can be added the same way
(`idrid_labels`, `idrid_images`, `ddr_labels`, `ddr_images`)."""),
    ("code", """from drhr.kaggle import guess_inputs, describe_inputs, prepare_data
INPUTS = guess_inputs("/kaggle/input")
# INPUTS["eyepacs_images"] = "/kaggle/input/..."   # override here if needed
describe_inputs(INPUTS)"""),
    ("md", """## 3. Manifests, patient-level split and image cache
Check the printed image counts (EyePACS train ≈ 35,126; Messidor-2 ≈ 1,744 gradable; APTOS = 3,662) and the
**native field-of-view** report: if most EyePACS images are upsampled at 1024 px, use a higher-resolution copy."""),
    ("code", """DATA = "/kaggle/working/data"
prepare_data(INPUTS, DATA, sizes=(256, 512, 768, 1024))
!du -sh {DATA}/cache
!ls {DATA}/manifests"""),
    ("md", """## Next
Save a version (Save & Run All). In `02_train`, use **Add Input → Your Work → Notebooks → this notebook**."""),
]

TRAIN = [
    ("md", """# 02 · Train and evaluate

**Settings:** Accelerator **GPU T4 x2**, Internet **on**.
**Inputs:** the output of `01_prepare_data` (Add Input → Your Work → Notebooks). To continue earlier runs, also
add the output of the previous version of *this* notebook (update it to the newest version each time).

Pick a stage below, then **Save Version → Save & Run All (Commit)**. A commit can run up to 12 hours; both GPUs
are used. Unfinished runs stop cleanly before the time limit; run the next version to continue them.

| Stage | What it runs | Approx. time on 2×T4 |
|---|---|---|
| `stage0` | 6 runs at 256 px: FastViT-SA12, MobileNetV4-Medium, ConvNeXt V2-Nano × learning rate 5e-4 / 1e-3 | 2–3 h |
| `stage1` | chosen backbone at 256 / 512 / 768 / 1024 px (resolution study) | 1–2 sessions |
| `stage2` | LG-Zoom at 1024 px with saliency vs. random tiles | 1 session |
| `stage2_ablation` | LG-Zoom with 4 / 16 tiles and without auxiliary losses | 1–2 sessions |"""),
    ("code", SETUP),
    ("code", """from drhr.kaggle import (find_prepared, localize_manifests, restore_runs, stage_experiments,
                         run_experiments, evaluate_runs, summarize)
PREPARED = find_prepared("/kaggle/input")
assert PREPARED, "add the output of 01_prepare_data as an input"
MANIFESTS, RUNS = "/kaggle/working/manifests", "/kaggle/working/runs"
localize_manifests(PREPARED, MANIFESTS)
restore_runs("/kaggle/input", RUNS)"""),
    ("md", """## Choose the stage
After `stage0`, set `ARCH` and `LR` to the best run by validation QWK and mild-DR AUC (see the summary table)."""),
    ("code", """STAGE = "stage0"          # stage0 -> stage1 -> stage2 -> stage2_ablation
ARCH = "fastvit_sa12"     # backbone chosen in stage 0
LR = "5e-4"               # learning rate chosen in stage 0
EXPERIMENTS = stage_experiments(STAGE, arch=ARCH, lr=LR)
for e in EXPERIMENTS:
    print(f"{e.name:<34} {e.size:>5} px  {e.args}")"""),
    ("code", """codes = run_experiments(EXPERIMENTS, MANIFESTS, RUNS, time_limit_hours=10.0, poll_seconds=600)"""),
    ("md", """## Evaluate every finished run
Internal EyePACS test split plus every external set that was prepared. 95% CIs are in each run's
`eval/metrics_*.json`; the table shows point estimates."""),
    ("code", """import pandas as pd
evaluate_runs(RUNS, MANIFESTS)
table = summarize(RUNS, f"{RUNS}/summary_all.csv")
with pd.option_context("display.max_rows", 200, "display.width", 250, "display.float_format", "{:.3f}".format):
    display(table)"""),
    ("md", """## Compare two runs on the same images (paired bootstrap)
Example for the resolution study: positive `diff_a_minus_b` for `mild_vs_none_auc` with a CI above 0 means
the higher resolution helps mild DR."""),
    ("code", """A = f"{RUNS}/s1_fastvitsa12_768/eval/pred_messidor2_768.csv"
B = f"{RUNS}/s1_fastvitsa12_256/eval/pred_messidor2_256.csv"
if os.path.exists(A) and os.path.exists(B):
    !python -m drhr.compare --a {A} --b {B}
else:
    print("edit A and B to two existing prediction files")"""),
]


def to_lines(text: str):
    lines = text.split("\n")
    return [line + "\n" for line in lines[:-1]] + [lines[-1]]


def build(cells) -> dict:
    out = []
    for kind, text in cells:
        if kind == "md":
            out.append({"cell_type": "markdown", "metadata": {}, "source": to_lines(text)})
        else:
            out.append({"cell_type": "code", "metadata": {}, "execution_count": None, "outputs": [],
                        "source": to_lines(text)})
    return {
        "cells": out,
        "metadata": {
            "kernelspec": {"display_name": "Python 3", "language": "python", "name": "python3"},
            "language_info": {"name": "python"},
        },
        "nbformat": 4,
        "nbformat_minor": 5,
    }


def main() -> None:
    folder = Path(__file__).resolve().parent.parent / "notebooks"
    folder.mkdir(parents=True, exist_ok=True)
    for name, cells in (("01_prepare_data.ipynb", PREPARE), ("02_train.ipynb", TRAIN)):
        (folder / name).write_text(json.dumps(build(cells), indent=1))
        print(f"wrote {folder / name} ({len(cells)} cells)")


if __name__ == "__main__":
    main()

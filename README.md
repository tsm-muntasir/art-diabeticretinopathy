# art-diabeticretinopathy: early diabetic retinopathy detection at high resolution, trained from scratch

Research code for the question: **does input resolution limit mild-DR (microaneurysm-only) detection for modern
architectures trained from scratch, and can a lesion-guided zoom network recover the high-resolution gain cheaply?**
See [docs/research_plan.md](docs/research_plan.md) for the hypotheses, experiments and paper plan, and
[docs/novelty_report.md](docs/novelty_report.md) for the literature analysis behind it.

Rules built into the code:
- **No pretrained weights.** Every model starts from random initialisation; `pretrained=True` raises an error.
- **Modern architectures** from [timm](https://github.com/huggingface/pytorch-image-models): ConvNeXt V2 by
  default; any timm name works (for example `mambaout_femto`, `efficientnetv2_rw_s`).
- **Patient-level splits** (both eyes of a patient stay in one split) and **patient-clustered bootstrap CIs**.
- **Free GPUs**: AMP, gradient checkpointing, and automatic resume so runs survive 12-hour session limits.

## Models

| Name | What it is |
|---|---|
| `--model timm --arch convnextv2_nano` | Single-branch baseline at `--img-size` (256 / 512 / 768 / 1024) |
| `--model lgzoom` | **LG-Zoom**: a global ConvNeXt V2 sees a downsampled image (`--global-size`) and predicts a lesion-evidence map; the top-K non-overlapping cells are cropped from the full-resolution image (`--num-tiles`, `--tile-size`), encoded by a small ConvNeXt V2 (`--local-arch`), pooled with gated attention MIL and fused with the global features |

Both output 4 cumulative logits (P(grade > k), k = 0..3), so one model gives any-DR, referable-DR and severe-DR
scores. Related prior work to cite: Zoom-in-Net (MICCAI 2017), GMIC (Medical Image Analysis 2021).

## Quick start on Kaggle

1. New notebook → Settings: **Accelerator GPU T4 x2**, **Internet on**.
2. Get the code and install timm:
   ```bash
   git clone https://github.com/tsm-muntasir/art-diabeticretinopathy.git
   cd art-diabeticretinopathy
   pip install -q timm
   ```
3. **Run the smoke test first** (about 2–5 minutes). It trains tiny models on synthetic images and checks every
   step end to end. It must print `SMOKE TEST PASSED`.
   ```bash
   python -m drhr.smoke --workdir /tmp/drhr_smoke
   python -m pytest -q
   ```
4. Follow `notebooks/kaggle_pilot.ipynb` for the real data, or use the commands below.

## Data

Add these as notebook inputs (search Kaggle Datasets / Competitions; check each licence):

| Dataset | Role | Labels |
|---|---|---|
| EyePACS 2015 (Kaggle "Diabetic Retinopathy Detection"; resized copies such as `diabetic-retinopathy-resized`) | training, internal test | `trainLabels.csv` (image, level) |
| Messidor-2 images + adjudicated grades (Krause et al. 2018, on Kaggle) | external test, clean labels | adjudicated DR grade, gradable flag |
| APTOS 2019 (Kaggle competition) | external test | `train.csv` (id_code, diagnosis) |
| IDRiD disease grading (IEEE DataPort) | external test | `Image name`, `Retinopathy grade` |
| DDR (GitHub nkicsl/DDR-dataset) | external test | `test.txt` (name label; 5 = ungradable) |

## Commands

```bash
# 1. manifests (one CSV per dataset)
python -m drhr.manifest eyepacs   --labels .../trainLabels.csv --images .../train --out manifests/eyepacs.csv
python -m drhr.manifest messidor2 --labels .../messidor_data.csv --images .../messidor-2 --out manifests/messidor2.csv
python -m drhr.manifest aptos     --labels .../train.csv --images .../train_images --out manifests/aptos.csv

# 2. patient-level 80/10/10 split of the training dataset
python -m drhr.split --manifest manifests/eyepacs.csv --out manifests/eyepacs_split.csv

# 3. crop the field of view and cache every size you need (writes manifests/<name>_<size>.csv)
python -m drhr.preprocess --manifest manifests/eyepacs_split.csv --cache-root /kaggle/working/cache --sizes 256 512 768 1024
python -m drhr.preprocess --manifest manifests/messidor2.csv     --cache-root /kaggle/working/cache --sizes 256 512 768 1024

# 4. train (re-run the same command to resume after a session ends)
python -m drhr.train --manifest manifests/eyepacs_split_512.csv --img-size 512 --batch-size 32 --out-dir runs/nano_512
python -m drhr.train --manifest manifests/eyepacs_split_768.csv --img-size 768 --batch-size 16 --accum-steps 2 \
    --grad-ckpt --out-dir runs/nano_768
python -m drhr.train --manifest manifests/eyepacs_split_1024.csv --img-size 1024 --model lgzoom --batch-size 16 \
    --accum-steps 2 --out-dir runs/lgzoom_1024

# 5. evaluate on the internal test split and external datasets (95% CIs by patient-clustered bootstrap)
python -m drhr.evaluate --checkpoint runs/nano_512/best.pt --splits test --out-dir runs/nano_512/eval \
    --manifests manifests/eyepacs_split_512.csv manifests/messidor2_512.csv manifests/aptos_512.csv

# 6. paired comparison of two models on the same images
python -m drhr.compare --a runs/nano_768/eval/pred_messidor2_768.csv --b runs/nano_512/eval/pred_messidor2_512.csv
```

Use both T4 GPUs on Kaggle by running two trainings in parallel, one per GPU:
`CUDA_VISIBLE_DEVICES=0 python -m drhr.train ... &` and `CUDA_VISIBLE_DEVICES=1 python -m drhr.train ... &`.

## Outputs

Each run directory contains `config.json`, `history.csv` (one row per epoch), `log.jsonl`, `best.pt` (best
validation `--select-metric`, default QWK), `last.pt` (for resuming) and `val_predictions_best.csv`.
`drhr.evaluate` writes `pred_<dataset>.csv`, `metrics_<dataset>.json` (every metric with 95% CI and the
confusion matrix) and `summary.csv`.

Metric names: `qwk`, `accuracy`, `recall_g0..g4`, and for the tasks `any_dr` (grade ≥ 1), `referable`
(grade ≥ 2), `severe_plus` (grade ≥ 3) and `mild_vs_none` (grade 1 vs 0): `_auc`, `_sens90` (sensitivity at 90%
specificity) and `_ece` (calibration error).

## Colab

Colab works the same way, with three differences: run `pip install -q timm`, keep the cache and runs on Google
Drive (`/content/drive/MyDrive/...`) so they survive disconnects, and use `--num-workers 2` because free Colab has
2 CPU cores (data loading will be slower than on Kaggle).

## Status

The code passed static checks but has not been run yet on a GPU machine; the smoke test is the first real run.
If it fails, send the full error output.

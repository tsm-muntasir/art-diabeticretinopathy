# art-diabeticretinopathy: early diabetic retinopathy detection at high resolution, trained from scratch

Research code for the question: **does input resolution limit mild-DR (microaneurysm-only) detection for modern
architectures trained from scratch, and can a lesion-guided zoom network recover the high-resolution gain cheaply?**

- [docs/research_plan.md](docs/research_plan.md): hypotheses, stages, go/no-go criteria and paper plan
- [docs/novelty_report.md](docs/novelty_report.md): literature analysis behind the idea
- [docs/backbone_check.md](docs/backbone_check.md): which modern backbones learn from scratch (synthetic check)
- [paper/](paper/): manuscript draft (LaTeX) with verified references; results are placeholders until the experiments run

Rules built into the code:
- **No pretrained weights.** Every model starts from random initialisation; `pretrained=True` raises an error.
- **Modern architectures** from [timm](https://github.com/huggingface/pytorch-image-models). Default:
  FastViT-SA12 (2023, convolution + attention). Any timm name works, for example `mobilenetv4_conv_medium` or
  `convnextv2_nano`.
- **Patient-level splits** (both eyes of a patient stay in one split) and **patient-clustered bootstrap CIs**.
- **Free GPUs:** AMP, gradient checkpointing, two GPUs in parallel and automatic resume across 12-hour sessions.

## Models

| Name | What it is |
|---|---|
| `--model timm --arch fastvit_sa12` | Single-branch baseline at `--img-size` (256 / 512 / 768 / 1024) |
| `--model lgzoom` | **LG-Zoom**: a global backbone sees a downsampled image (`--global-size`) and predicts a lesion-evidence map; the top-K non-overlapping cells are cropped from the full-resolution image (`--num-tiles`, `--tile-size`), encoded by a small backbone (`--local-arch`), pooled with gated attention MIL and fused with the global features |

Both output 4 cumulative logits (P(grade > k), k = 0..3), so one model gives any-DR, referable-DR and severe-DR
scores. Related prior work to cite: Zoom-in-Net (MICCAI 2017), GMIC (Medical Image Analysis 2021).

## Running on Kaggle (recommended)

Two notebooks in `notebooks/` do everything. Import each one in Kaggle (**File → Import Notebook → GitHub**,
or upload the `.ipynb`), then:

1. **`01_prepare_data`** (run once). Settings: GPU T4 x2, Internet on. Add inputs: an EyePACS 2015 copy,
   Messidor-2 with `messidor_data.csv`, and the APTOS 2019 competition data. Run with
   **Save Version → Save & Run All**. It runs the GPU smoke test and the sanity check, builds manifests and the
   patient-level split, and caches images at 256/512/768/1024 px. It also reports each dataset's native
   resolution: if most EyePACS images are upsampled at 1024 px, use a higher-resolution copy.
2. **`02_train`** (once per stage). Add the output of `01_prepare_data` as an input, set `STAGE`
   (`stage0` → `stage1` → `stage2` → `stage2_ablation`), and run with **Save & Run All**. Both GPUs are used.
   To continue unfinished runs, add the previous version's output of this notebook as an input too.

Each commit can run up to 12 hours. Trainings stop cleanly before the limit and resume from `last.pt` next time.

## Command-line use

The notebooks call these commands; they also work on any machine with a GPU.

```bash
git clone https://github.com/tsm-muntasir/art-diabeticretinopathy.git
cd art-diabeticretinopathy && pip install -r requirements.txt   # plus PyTorch 2.x

python -m drhr.smoke --workdir /tmp/drhr_smoke     # end-to-end check, prints SMOKE TEST PASSED
python -m drhr.sanity --workdir /tmp/drhr_sanity   # models must learn a synthetic task, prints SANITY CHECK PASSED
python -m pytest -q

# 1. manifests (one CSV per dataset) and a patient-level 80/10/10 split of the training set
python -m drhr.manifest eyepacs   --labels .../trainLabels.csv --images .../train --out data/manifests/eyepacs.csv
python -m drhr.manifest messidor2 --labels .../messidor_data.csv --images .../messidor-2 --out data/manifests/messidor2.csv
python -m drhr.manifest aptos     --labels .../train.csv --images .../train_images --out data/manifests/aptos.csv
python -m drhr.split --manifest data/manifests/eyepacs.csv --out data/manifests/eyepacs_split.csv

# 2. crop the field of view and cache every size (writes data/manifests/<name>_<size>.csv with a native_px column)
python -m drhr.preprocess --manifest data/manifests/eyepacs_split.csv --cache-root data/cache --sizes 256 512 768 1024

# 3. train (re-run the same command to resume)
python -m drhr.train --manifest data/manifests/eyepacs_split_512.csv --img-size 512 --out-dir runs/fastvit_512
python -m drhr.train --manifest data/manifests/eyepacs_split_1024.csv --img-size 1024 --model lgzoom \
    --batch-size 16 --accum-steps 2 --out-dir runs/lgzoom_1024

# 4. evaluate on the internal test split and external sets; 5. paired comparison of two runs
python -m drhr.evaluate --checkpoint runs/fastvit_512/best.pt --splits test --out-dir runs/fastvit_512/eval \
    --manifests data/manifests/eyepacs_split_512.csv data/manifests/messidor2_512.csv data/manifests/aptos_512.csv
python -m drhr.compare --a runs/a/eval/pred_messidor2_768.csv --b runs/b/eval/pred_messidor2_256.csv
```

Other tools: `drhr.relocate` rewrites manifest paths when the cache moves; `drhr.kaggle` holds the notebook
helpers (input discovery, experiment queue over all GPUs, evaluation of all runs, summary table).

## Datasets

| Dataset | Role | Labels |
|---|---|---|
| EyePACS 2015 (Kaggle "Diabetic Retinopathy Detection"; resized copies on Kaggle Datasets) | training, internal test | `trainLabels.csv` (image, level) |
| Messidor-2 + adjudicated grades (Krause et al. 2018) | external test, clean labels | `messidor_data.csv` |
| APTOS 2019 (Kaggle competition) | external test | `train.csv` (id_code, diagnosis) |
| IDRiD disease grading | external test | `Image name`, `Retinopathy grade` |
| DDR | external test | `test.txt` (name label; 5 = ungradable, dropped) |

Check each dataset's licence before publishing results.

## Outputs

Each run folder has `config.json`, `history.csv` (one row per epoch), `log.jsonl`, `best.pt` (best validation
QWK), `last.pt` (for resuming) and `val_predictions_best.csv`. Evaluation writes `pred_<set>.csv`,
`metrics_<set>.json` (every metric with a 95% CI and the confusion matrix) and `summary.csv`.

Metrics: `qwk`, `accuracy`, `recall_g0`..`recall_g4`, and for `any_dr` (grade ≥ 1), `referable` (grade ≥ 2),
`severe_plus` (grade ≥ 3) and `mild_vs_none` (grade 1 vs 0): `_auc`, `_sens90` (sensitivity at 90% specificity)
and `_ece` (calibration error).

## Colab

Colab works with the command-line steps. Keep `data/` and `runs/` on Google Drive so they survive disconnects,
and use `--num-workers 2` (free Colab has 2 CPU cores, so data loading is slower than on Kaggle).

## Testing

GitHub Actions runs the unit tests, the smoke test and the sanity check on CPU for every push. The GPU-only
paths (mixed precision, channels-last) are first exercised by the smoke test in `01_prepare_data`.
The `backbone-check` workflow (Actions → backbone-check → Run workflow) reproduces the table in
[docs/backbone_check.md](docs/backbone_check.md) and accepts a training seed.

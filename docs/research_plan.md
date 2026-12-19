# Research plan: high-resolution early-DR detection with models trained from scratch

## Constraints

- A modern architecture must be used.
- No pretrained weights: every model starts from random initialisation.
- Compute: free Kaggle or Colab GPUs (T4, 16 GB; about 12 h per session; Kaggle about 30 GPU-hours per week).

Because pretrained foundation models are excluded, the earlier "Gap A" (resolution limits of retinal foundation
models) is reframed for modern architectures trained from scratch.

## Hypotheses

- **H1 (finding).** For modern architectures trained from scratch, detection of mild DR (ICDR grade 1,
  microaneurysms only) depends strongly on input resolution. A microaneurysm is under 125 µm across; at 224–512 px
  a 45° field gives about 25–58 µm per pixel, so it covers only a few pixels. Many recent DR papers train at
  224–512 px.
- **H2 (method).** A lesion-guided dual-scale network (LG-Zoom) recovers most of the high-resolution gain at a
  fraction of the compute of a single network run on the full high-resolution image.

## Positioning against prior work

| Work | What it did | How this project differs |
|---|---|---|
| Zoom-in-Net (MICCAI 2017) | Attention picks suspicious regions; high-resolution patches classified with CNNs | Modern ConvNeXt V2 blocks trained from scratch; ordinal outputs; mild-DR focus; controlled resolution study |
| GMIC (Medical Image Analysis 2021) | Global saliency + local patches for mammography | DR-specific tile scale (microaneurysm size), external validation on clean-label DR sets |
| TMIL (IEEE 2024) | High-resolution patches with multiple-instance learning for DR | Saliency-guided selection instead of all patches; compute–accuracy trade-off measured |
| Kaggle 2015 winners | Trained from scratch at up to 512–768 px | No controlled per-grade analysis; no external validation |

The zoom idea itself is not new. The paper has to win on (1) controlled evidence for H1 with confidence intervals,
(2) a DR-specific design that beats single-scale baselines at equal or lower compute, and (3) external validation.

## Data

- **Training:** EyePACS 2015 train set (35,126 images), patient-level 80/10/10 split stratified by each patient's
  worst grade (`drhr.split`).
- **External tests:** Messidor-2 with adjudicated grades (clean labels; the main test for mild DR), IDRiD (516),
  APTOS 2019 (3,662; no patient ids, image-level bootstrap), DDR test split (4,105).
- **Later (Stage 3):** lesion masks from IDRiD (81), DDR (757) and FGADR (1,842, on request) for saliency
  supervision and microaneurysm-localisation analysis; MAPLES-DR masks for evaluation.

## Stages

### Stage 0: set-up (days 1–2)

1. Run `python -m drhr.smoke` and `python -m pytest -q` on Kaggle.
2. Build manifests, split EyePACS, cache 256/512/768/1024 px images. Save the cache as a Kaggle dataset so later
   sessions start immediately.
3. Learning-rate check at 256 px (cheap): `--lr` 2e-4, 5e-4 and 1e-3 for 15 epochs; keep the best by validation QWK.

### Stage 1: resolution study, H1 (weeks 1–2)

- Model: ConvNeXt V2-Nano (`convnextv2_nano`) from scratch at 256, 512 and 768 px (1024 if budget allows),
  30 epochs, same recipe otherwise.
- Second architecture for generality: one of `mambaout_femto` or `efficientnetv2_rw_s` at 256/512/768.
- Evaluate every run on the EyePACS test split and all external sets.
- **Go / no-go:** on Messidor-2, `mild_vs_none_auc` at 768 px minus 256 px must be positive with a 95% paired
  bootstrap CI that excludes 0 (`drhr.compare`). If not, H1 fails: pivot to the deployment-sensitivity idea (Gap B in [novelty_report.md](novelty_report.md))
  using the saved predictions.

### Stage 2: LG-Zoom, H2 (weeks 3–4)

- Default: global ConvNeXt V2-Nano at 512 px on the 1024 px image, 8 tiles of 224 px, local ConvNeXt V2-Pico.
- Compare at matched training budget: Nano@512, Nano@1024 (single branch), LG-Zoom@1024.
- Report accuracy and cost (GMACs per image, peak memory, images per second).
- Ablations: random tiles (`--select random`); K ∈ {4, 8, 16}; tile size ∈ {160, 224, 320}; no auxiliary losses
  (`--aux-weight 0 --sal-weight 0`); global size 384 vs 512.

### Stage 3: DR-specific contribution (weeks 5–6)

- Lesion-mask-supervised saliency: add a pixel loss on the saliency map for images that have red-lesion masks
  (IDRiD, DDR, FGADR), keeping the image-level MIL loss for the rest. This is the main candidate for a design
  element that Zoom-in-Net and GMIC do not have.
- Microaneurysm localisation: how often selected tiles contain annotated microaneurysms (hit rate on IDRiD/DDR/
  MAPLES-DR masks), compared with Grad-CAM of the single-branch models.

### Stage 4: final experiments and writing (weeks 7–10)

- Three seeds for the main models; mean ± SD plus bootstrap CIs.
- Per-grade sensitivity, calibration (ECE), failure cases (image quality, camera).
- Target journal: Computers in Biology and Medicine (alternatives: Computerized Medical Imaging and Graphics,
  Biomedical Signal Processing and Control, IEEE JBHI).

## Compute budget (rough; confirm with the images/second printed in the training log)

| Model | GMACs per image (approx.) | 30 epochs on ~28k images, one T4 |
|---|---|---|
| Nano @ 256 | 3 | about 1 h |
| Nano @ 512 | 13 | about 2–4 h |
| Nano @ 768 | 29 | about 6–10 h |
| Nano @ 1024 | 51 | about 12–20 h (two sessions; resume is automatic) |
| LG-Zoom @ 1024 (8 tiles) | 24 | about 6–10 h |

Use both Kaggle T4s by running two experiments in parallel (one per GPU).

## What every results table must include

- Patient-level splits; external sets never used for model selection.
- AUC for any DR, referable DR and mild vs none; sensitivity at 90% specificity; QWK; per-grade recall; ECE.
- 95% patient-clustered bootstrap CIs and paired comparisons (`drhr.compare`).
- Parameters and GMACs.
- Reviewers may ask about pretrained models. If your supervisor allows a pretrained model as a reference baseline
  only, include one; otherwise cite published numbers and justify training from scratch (high-resolution inputs
  differ from low-resolution pretraining, no dependence on restricted weights, small deployable models).

## Risks

| Risk | Mitigation |
|---|---|
| Resolution helps less than expected (H1 fails) | Go/no-go after Stage 1; pivot to Gap B with saved predictions |
| EyePACS grade-1 labels are noisy | Judge mild-DR results on Messidor-2 adjudicated grades |
| LG-Zoom does not beat Nano@1024 | Still publishable if it matches at much lower cost; strengthen with Stage 3 |
| Session limits | Automatic resume from `last.pt`; `--time-limit-hours` stops cleanly |
| Similar paper appears | Re-check the literature monthly; post a preprint once Stage 2 results are solid |

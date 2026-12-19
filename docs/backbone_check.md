# Backbone trainability check (synthetic overfit test)

`python -m drhr.sanity` trains a model from random initialisation on a small set of synthetic fundus images whose
grade is a fixed function of the number of small dark-red dots and yellow spots. It then scores the model **on its
own training images**. A model that cannot fit its own training set has a training problem; overfitting is not the
explanation. The check ran on GitHub Actions CPU runners before any real-data experiment.

**Setup:** 50 synthetic patients (100 images), patient-level split with 80 training images (class counts 26 / 17 /
12 / 14 / 11 for grades 0–4). Input 128 px (LG-Zoom: 256 px image, 128 px global view, 4 tiles of 64 px). 60 epochs
of 5 steps (batch 16), AdamW with learning rate 1e-3 unless noted, 2 warm-up epochs then cosine decay, no stochastic
depth, natural class mix, training augmentation on, no pretrained weights. The model with the best constant
prediction (one grade for every image) has a training loss of **0.586** on this set.

**Run:** training seed 42, 19 December 2026, torch 2.16.0+cpu, timm 1.0.32. All numbers below come from one run of
the `backbone-check` workflow on commit `dd90850`
([run 50459274852](https://github.com/tsm-muntasir/art-diabeticretinopathy/actions/runs/50459274852)).

## Results

| Model (year) | Params | Loss at epoch 10 | Final loss | QWK | Any-DR AUC | Referable AUC | Learned? |
|---|---|---|---|---|---|---|---|
| ResNet-18 (2015, control) | 11.2 M | 0.343 | 0.191 | 0.846 | 1.000 | 1.000 | yes |
| FastViT-T8 (2023) | 3.3 M | 0.335 | 0.214 | 0.843 | 0.999 | 1.000 | yes |
| FastViT-T12 (2023) | 6.5 M | 0.331 | 0.172 | 0.948 | 1.000 | 1.000 | yes |
| FastViT-SA12 (2023) | 10.6 M | 0.326 | 0.181 | 0.939 | 1.000 | 1.000 | yes |
| MobileNetV4-Conv-Small (2024) | 2.5 M | 1.841 | 0.298 | 0.793 | 0.961 | 0.999 | yes |
| MobileNetV4-Conv-Medium (2024) | 8.4 M | 0.894 | 0.253 | 0.935 | 0.995 | 1.000 | yes |
| MobileNetV4-Hybrid-Medium (2024) | 9.8 M | 0.868 | 0.279 | 0.937 | 0.998 | 1.000 | yes |
| RepViT-M1.1 (2024) | 7.8 M | 0.536 | 0.240 | 0.909 | 0.956 | 1.000 | yes |
| ConvNeXt V2-Atto (2023) | 3.4 M | 0.606 | 0.589 | 0.000 | 0.596 | 0.578 | no |
| ConvNeXt V2-Nano (2023) | 15.0 M | 0.652 | 0.594 | 0.000 | 0.651 | 0.384 | no |
| ConvNeXt-Atto (V1, 2022) | 3.4 M | 0.654 | 0.594 | 0.000 | 0.570 | 0.489 | no |
| InceptionNeXt-Atto (2024) | 3.2 M | 0.634 | 0.587 | 0.000 | 0.547 | 0.783 | no |
| MambaOut-Femto (2024) | 6.2 M | 0.670 | 0.589 | 0.000 | 0.525 | 0.253 | no |
| EfficientNetV2-RW-T (2021) | 12.6 M | 0.866 | 0.603 | 0.457 | 0.760 | 0.949 | partly |
| LG-Zoom, FastViT-T8 branches | 7.0 M | 0.970* | 0.681* | 0.956 | 1.000 | 1.000 | yes |
| LG-Zoom, MobileNetV4-Conv-Small branches | 4.7 M | 1.488* | 0.813* | 0.907 | 0.885 | 1.000 | yes |
| LG-Zoom, ConvNeXt V2-Atto branches | 7.0 M | 1.623* | 1.524* | 0.000 | 0.278 | 0.581 | no |

"Learned" means QWK ≥ 0.6 and referable-DR AUC ≥ 0.85 (the thresholds of `drhr.sanity`). QWK 0.000 means the model
gave every training image the same grade. \*LG-Zoom's training loss also contains the auxiliary and saliency terms,
so it cannot be compared with the single-branch losses.

**Attempts to make ConvNeXt V2-Atto learn** (same run; none succeeded):

| Change | Training images | Steps | Final loss | Constant-prediction loss | QWK | Any-DR AUC | Referable AUC |
|---|---|---|---|---|---|---|---|
| Learning rate 3e-4 | 80 | 300 | 0.591 | 0.586 | 0.000 | 0.637 | 0.480 |
| Learning rate 3e-3 | 80 | 300 | 0.589 | 0.586 | 0.000 | 0.578 | 0.587 |
| Batch size 4 | 80 | 1,200 | 0.589 | 0.586 | 0.000 | 0.605 | 0.561 |
| 200 epochs | 80 | 1,000 | 0.573 | 0.586 | 0.000 | 0.569 | 0.466 |
| 400 patients (644 training images), 30 epochs | 644 | 1,200 | 0.580 | 0.584 | 0.000 | 0.519 | 0.526 |
| No augmentation | 80 | 300 | 0.589 | 0.586 | 0.000 | 0.769 | 0.807 |
| Easy control task (large bright blobs) | 80 | 300 | 0.615 | 0.601 | 0.000 | 0.352 | 0.482 |

On the easy control task, LG-Zoom with ConvNeXt V2-Atto branches did learn (QWK 0.969, any-DR AUC 1.000, referable
AUC 0.999).

## What this does and does not show

- The data pipeline, labels, loss and decoding work. ResNet-18, FastViT, MobileNetV4 and RepViT reached QWK
  0.79–0.95 on their training images.
- ResNet-18 and FastViT learned fastest: their training loss was about 0.33 by epoch 10, well below the 0.586 of a
  constant prediction. MobileNetV4 started badly (loss 0.87–1.84 at epoch 10, above the constant level) and
  recovered by epoch 60. RepViT was in between.
- ConvNeXt V1/V2, InceptionNeXt and MambaOut gave every image the same grade. Their final losses (0.587–0.594)
  stayed at the constant-prediction level, and none of the changes tried on ConvNeXt V2-Atto helped. The cause was
  not investigated.
- EfficientNetV2-RW-T is borderline: it partly learned in this run but predicted a single grade in an earlier run.
- LG-Zoom trains with FastViT and MobileNetV4 branches but not with ConvNeXt V2-Atto branches, except on the easy
  control task. A possible reason is that the saliency loss gives the backbone a local training signal; this was not
  tested.
- **The results are not exactly repeatable.** CPU training on GitHub's runners is not bit-for-bit reproducible.
  Earlier diagnostic runs of the same configurations gave, for example, QWK 0.909 for MobileNetV4-Conv-Small (0.793
  here) and 0.000 for EfficientNetV2-RW-T (0.457 here). Every other model had the same learned / not-learned outcome
  in both runs. Every number comes from one training seed.
- It does **not** show that these models fail on about 28,000 real training images over tens of thousands of
  optimisation steps. Stage 0 of the research plan compares FastViT-SA12, MobileNetV4-Conv-Medium and ConvNeXt
  V2-Nano on real data to settle this.

The project default is therefore FastViT-SA12 (a 2023 hybrid convolution-attention network) for the single-branch
model and the LG-Zoom global branch, with FastViT-T8 as the LG-Zoom tile encoder.

## How to reproduce

GitHub → **Actions → backbone-check → Run workflow**, optionally with another training seed. The workflow runs one
job per row above. The run summary shows the combined table, which is also saved as the `backbone-check-table`
artifact (Markdown table plus all results as JSON). Locally: `python -m drhr.sanity --no-assert --models timm
--arch convnextv2_atto` (see `python -m drhr.sanity --help`).

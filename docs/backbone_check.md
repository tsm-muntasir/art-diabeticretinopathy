# Backbone trainability check (synthetic overfit test)

`python -m drhr.sanity` trains a model from random initialisation on a small set of synthetic fundus images whose
grade is a fixed function of the number of small dark-red dots and yellow spots. It then scores the model **on its
own training images**. A model that cannot fit its own training set has a training problem; overfitting is not the
explanation. The check ran on GitHub Actions CPU runners before any real-data experiment.

**Setup:** 50 synthetic patients (100 images), patient-level split with 80 training images (class counts 26 / 17 /
12 / 14 / 11 for grades 0–4). Input 128 px (LG-Zoom: 256 px image, 128 px global view, 4 tiles of 64 px, same
backbone in both branches). 60 epochs of 5 steps (batch 16), AdamW with learning rate 1e-3 unless noted, 2 warm-up
epochs then cosine decay, no stochastic depth, natural class mix, training augmentation on, no pretrained weights.
A constant prediction (the same grade probabilities for every image) has a training loss of **0.586** on this set.

**Runs:** three training seeds (42, 43, 44) on commit `28df0a9`, 19 December 2026, torch 2.16.0+cpu, timm 1.0.32:
[seed 42](https://github.com/tsm-muntasir/art-diabeticretinopathy/actions/runs/50462201043),
[seed 43](https://github.com/tsm-muntasir/art-diabeticretinopathy/actions/runs/50462240601),
[seed 44](https://github.com/tsm-muntasir/art-diabeticretinopathy/actions/runs/50462242721).
The same numbers are in Table 5 and Appendix Table A.1 of the manuscript draft (`paper/`).

## Results

A run counts as **learned** if QWK ≥ 0.6 and referable-DR AUC ≥ 0.85 on the training images (the thresholds of
`drhr.sanity`). QWK 0.000 means the model gave every training image the same grade.

| Model (year) | Params | Runs learned | Median QWK | QWK range | Median final loss |
|---|---|---|---|---|---|
| ResNet-18 (2015, control) | 11.2 M | 3/3 | 0.922 | 0.917–0.937 | 0.186 |
| FastViT-T8 (2023) | 3.3 M | 3/3 | 0.843 | 0.825–0.938 | 0.183 |
| FastViT-T12 (2023) | 6.5 M | 3/3 | 0.901 | 0.862–0.948 | 0.172 |
| FastViT-SA12 (2023) | 10.6 M | 3/3 | 0.939 | 0.933–0.943 | 0.181 |
| MobileNetV4-Conv-Small (2024) | 2.5 M | 3/3 | 0.909 | 0.820–0.914 | 0.272 |
| MobileNetV4-Conv-Medium (2024) | 8.4 M | 3/3 | 0.927 | 0.828–0.935 | 0.246 |
| MobileNetV4-Hybrid-Medium (2024) | 9.8 M | 3/3 | 0.924 | 0.820–0.937 | 0.232 |
| RepViT-M1.1 (2024) | 7.8 M | 3/3 | 0.909 | 0.877–0.917 | 0.240 |
| EfficientNetV2-RW-T (2021) | 12.6 M | 2/3 | 0.842 | 0.000–0.933 | 0.409 |
| ConvNeXt-Atto (V1, 2022) | 3.4 M | 0/3 | 0.000 | 0.000–0.000 | 0.592 |
| ConvNeXt V2-Atto (2023) | 3.4 M | 0/3 | 0.000 | 0.000–0.000 | 0.588 |
| ConvNeXt V2-Nano (2023) | 15.0 M | 0/3 | 0.000 | 0.000–0.000 | 0.591 |
| InceptionNeXt-Atto (2024) | 3.2 M | 0/3 | 0.000 | 0.000–0.000 | 0.584 |
| MambaOut-Femto (2024) | 6.2 M | 0/3 | 0.000 | 0.000–0.000 | 0.589 |
| LG-Zoom, FastViT-T8 branches | 7.0 M | 3/3 | 0.957 | 0.956–0.967 | 0.669* |
| LG-Zoom, MobileNetV4-Conv-Small branches | 4.7 M | 3/3 | 0.922 | 0.909–0.948 | 0.764* |
| LG-Zoom, ConvNeXt V2-Atto branches | 7.0 M | 0/3 | 0.000 | 0.000–0.000 | 1.515* |

\*LG-Zoom's training loss also contains the auxiliary and saliency terms, so it cannot be compared with the
single-branch losses.

**Attempts to make ConvNeXt V2-Atto learn** (three seeds each):

| Change | Training images | Steps | Runs learned | QWK per seed (42, 43, 44) | Median final loss |
|---|---|---|---|---|---|
| None (default) | 80 | 300 | 0/3 | 0.000, 0.000, 0.000 | 0.588 |
| Learning rate 3e-4 | 80 | 300 | 0/3 | 0.000, 0.000, 0.000 | 0.591 |
| Learning rate 3e-3 | 80 | 300 | 0/3 | 0.000, 0.000, 0.000 | 0.588 |
| Batch size 4 | 80 | 1,200 | 0/3 | 0.000, 0.000, 0.000 | 0.588 |
| 200 epochs | 80 | 1,000 | 0/3 | 0.000, 0.000, 0.000 | 0.611 |
| 400 patients (644 training images), 30 epochs | 644 | 1,200 | 0/3 | 0.000, 0.000, 0.000 | 0.600 |
| No augmentation | 80 | 300 | 0/3 | 0.000, 0.000, 0.000 | 0.589 |
| Easy control task (large bright blobs) | 80 | 300 | 1/3 | 0.000, 0.000, 0.882 | 0.580 |
| LG-Zoom branches, easy control task | 80 | 300 | 1/3 | 0.964, 0.503, 0.000 | 1.076* |

Constant-prediction losses: 0.586 (80 images), 0.584 (644 images), 0.601 (easy control task).

## What this does and does not show

- The data pipeline, labels, loss and decoding work. ResNet-18, FastViT, MobileNetV4 and RepViT fitted their
  training images in every run (median QWK 0.843–0.939).
- ConvNeXt V1/V2, InceptionNeXt and MambaOut gave every image the same grade in all 15 runs. Their final losses stayed
  at the constant-prediction level, and none of the changes tried on ConvNeXt V2-Atto helped. The cause was not
  investigated.
- EfficientNetV2-RW-T is unstable: it learned in two of three runs.
- LG-Zoom trains with FastViT and MobileNetV4 branches but not with ConvNeXt V2-Atto branches, except in one run of
  the easy control task.
- **CPU training on GitHub's runners is not bit-for-bit reproducible.** Three runs with seed 42 on different commits
  and runners gave QWK 0.846, 0.863 and 0.917 for ResNet-18 and 0.793, 0.909 and 0.909 for MobileNetV4-Conv-Small;
  EfficientNetV2-RW-T learned in two of them. The ConvNeXt group failed in every run.
- It does **not** show that these models fail on about 28,000 real training images over tens of thousands of
  optimisation steps. Stage 0 of the research plan compares FastViT-SA12, MobileNetV4-Conv-Medium and ConvNeXt
  V2-Nano on real data to settle this.

The project default is therefore FastViT-SA12 (a 2023 hybrid convolution-attention network) for the single-branch
model and the LG-Zoom global branch, with FastViT-T8 as the LG-Zoom tile encoder.

## How to reproduce

GitHub → **Actions → backbone-check → Run workflow**, with the training seed as input. The workflow runs one job
per configuration; the run summary shows the combined table, which is also saved as the `backbone-check-table`
artifact (Markdown table plus all results as JSON). Locally: `python -m drhr.sanity --no-assert --models timm
--arch convnextv2_atto --seed 43` (see `python -m drhr.sanity --help`).

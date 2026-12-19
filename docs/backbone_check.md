# Backbone trainability check (synthetic overfit test)

`python -m drhr.sanity` trains a model from random initialisation on 80 synthetic fundus images whose grade is a
fixed function of the number of small dark-red dots and yellow spots, then scores the model **on those same
training images**. A model that cannot fit its own training set points to a training problem, not to
overfitting. This check was run on GitHub Actions CPU runners before any real-data experiment.

**Setup:** 128 px input (LG-Zoom: 256 px image, 128 px global view, 4 tiles of 64 px), 60 epochs, batch 16,
AdamW with learning rate 1e-3 unless noted, cosine schedule, training augmentation on, no pretrained weights.

| Model (year) | Params | QWK | Any-DR AUC | Referable AUC | Learned? |
|---|---|---|---|---|---|
| ResNet-18 (2015, control) | 11.2 M | 0.846 | 1.000 | 1.000 | yes |
| FastViT-T8 (2023) | 3.3 M | 0.843 | 0.999 | 1.000 | yes |
| FastViT-T12 (2023) | 6.5 M | 0.948 | 1.000 | 1.000 | yes |
| FastViT-SA12 (2023) | 10.6 M | 0.939 | 1.000 | 1.000 | yes |
| MobileNetV4-Conv-Small (2024) | 2.5 M | 0.909 | 0.927 | 1.000 | yes |
| MobileNetV4-Conv-Medium (2024) | 8.4 M | 0.935 | 0.995 | 1.000 | yes |
| MobileNetV4-Hybrid-Medium (2024) | 9.8 M | 0.937 | 0.998 | 1.000 | yes |
| RepViT-M1.1 (2024) | 7.8 M | 0.909 | 0.956 | 1.000 | yes |
| ConvNeXt V2-Atto (2023) | 3.4 M | 0.000 | 0.633 | 0.619 | no |
| ConvNeXt V2-Nano (2023) | 15.0 M | 0.000 | 0.651 | 0.384 | no |
| ConvNeXt-Atto (V1, 2022) | 3.4 M | 0.000 | 0.570 | 0.489 | no |
| InceptionNeXt-Atto (2024) | 3.2 M | 0.000 | 0.547 | 0.783 | no |
| MambaOut-Femto (2024) | 6.2 M | 0.000 | 0.525 | 0.253 | no |
| EfficientNetV2-RW-T (2021) | 12.6 M | 0.000 | 0.545 | 0.420 | no |
| LG-Zoom, FastViT-T8 branches | 7.0 M | 0.956 | 1.000 | 1.000 | yes |
| LG-Zoom, ConvNeXt V2-Atto branches | 7.1 M | 0.000 | 0.390 | 0.478 | no |

QWK 0.000 means the model predicted the same grade for every image; its training loss stayed at the value of a
constant prediction.

**Extra ConvNeXt V2-Atto runs, all without learning (QWK 0.000):** learning rate 3e-4 and 3e-3; batch size 4
(1,200 steps); 200 epochs (1,000 steps); 800 training images for 30 epochs (1,500 steps); no augmentation; and a
much easier control task with large bright blobs. The LG-Zoom version with ConvNeXt V2-Atto branches did learn
the easy control task (QWK 0.969), probably because its saliency loss gives the backbone a local training
signal.

## What this does and does not show

- The data pipeline, labels, loss and decoding work: ResNet-18 and the BatchNorm-based modern backbones fit the
  task within about 10 epochs.
- In this small-budget, from-scratch regime, the ConvNeXt family (ConvNeXt V1/V2, InceptionNeXt, MambaOut)
  learned extremely slowly. These models share a non-overlapping 4×4 "patchify" stem; whether the stem is the
  cause has not been tested.
- It does **not** show that these models fail on 28,000 real images with about 25,000 optimisation steps.
  Stage 0 compares FastViT-SA12, MobileNetV4-Medium and ConvNeXt V2-Nano on real data to settle this.

The project default is therefore FastViT-SA12 (a 2023 hybrid convolution-attention network) for the single
branch and the LG-Zoom global branch, with FastViT-T8 as the LG-Zoom tile encoder.

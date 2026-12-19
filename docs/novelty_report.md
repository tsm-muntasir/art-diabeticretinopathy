# Finding novelty in deep learning for diabetic retinopathy (DR)

> **Update:** you cannot use pretrained models, so Gap A is reframed for modern architectures trained from scratch. The current plan is in [research_plan.md](research_plan.md) and the code is in this repository.

Literature snapshot as of mid-December 2026. This was a targeted search, not a systematic review. "Not found" means I did not find it, not that it does not exist. Reference numbers [R#] point to Section 7.

## 1. Bottom line

- A new CNN, transformer or hybrid that reports accuracy on APTOS 2019 or EyePACS is no longer enough for a good Q1 journal. Many such papers also fail to reproduce.
- The popular "trustworthy AI" angles for DR (domain generalization, test-time adaptation, conformal prediction, concept bottlenecks, explanation faithfulness, fairness, distillation, foundation-model benchmarks, multimodal LLMs) each already have several 2025–2026 papers.
- Novelty is still available in narrower, clinically defined problems. Three I could not find addressed:
  - **Gap A.** The resolution bottleneck of retinal foundation models for mild DR (microaneurysm-only disease).
  - **Gap B.** Certifying referral sensitivity when a model moves to a new clinic, where camera and prevalence both change.
  - **Gap C.** Rule-auditable detection of severe NPDR using the clinical 4-2-1 rule, including venous beading.
- If you can get hospital access, a new multi-camera, double-graded local dataset (**Option D**) is the most reliable source of novelty.
- **Recommendation for a CSE student working with public data: Gap A.** Run the 2–3 week pilot described under Gap A before committing. Choose D instead if you get hospital data, B if you are strong in statistics, and C if you have an ophthalmologist co-author.

## 2. Directions that are already crowded

| Direction | Recent examples | Verdict |
|---|---|---|
| New CNN/ViT/hybrid/attention model on APTOS or EyePACS | An independent re-run of one APTOS paper reached QWK 0.82 against a reported 0.954 [R1]. A replication of the original Google DR study reached AUC 0.951 (EyePACS) and 0.853 (Messidor-2) against a reported 0.99 [R2]. | Avoid |
| Domain generalization | GDRNet and the GDRBench benchmark (MICCAI 2023) [R3]; WACV 2025 [R4]; lesion prototypes learned from severity labels (Nov 2026) [R5] | Crowded |
| Test-time and source-free adaptation | CF-NODE, counterfactual test-time adaptation on five DR datasets (Oct 2026) [R6]; source-free DR grading (CVPR 2025) [R7] | Crowded |
| Uncertainty and conformal prediction | Ordinal conformal prediction with external validation (Diagnostics, Aug 2026) [R8]; uncertainty-aware RETFound last layer (Jul 2026) [R9]; evidential deep learning under shift (Sci Rep 2026) [R10] | Done |
| Concept bottlenecks and explanation faithfulness | Concept bottleneck models under domain shift (2026) [R11]; lesion-aware explanations evaluated on MAPLES-DR (Nov 2026) [R12]; causal token attribution (Nov 2026) [R13] | Done |
| Foundation-model benchmarking | RetBench (MICCAI 2025) [R14]; FOCUS (Sep 2026) [R15]; calibration benchmark of frozen encoders (Front Med 2026) [R16]; cost-benefit study (2025) [R17] | Done |
| Fairness | FairVision (TPAMI 2026) [R18]; fair adaptive scaling for DR (TVST 2025) [R19] | Done |
| Lightweight models and distillation | OrthKD (Jul 2026) [R20]; distillation across teacher architectures (Oct 2026) [R21] | Done |
| Multimodal LLMs | Fundus-R1, RL-trained on public data (Apr 2026) [R22]; RETINA-SAFE hallucination benchmark (Apr 2026) [R23] | Hot, crowded, heavy compute |
| Handheld and ultra-widefield (UWF) images | Calibration fails from tabletop to handheld cameras (Sci Rep 2026) [R24]; UWF4DR challenge benchmark (2026) [R25] | Crowded |
| Quadrant- or feature-based interpretable grading | Automated feature-based grading (Eye 2022) [R26]; quadrant VLMs (Dec 2025, Jun 2026) [R27, R38]; ProConMV [R28] | Partly done; Gap C covers what is left |

## 3. Open gaps

### Gap A: Resolution bottleneck of retinal foundation models for mild DR

**Why it matters.** Mild NPDR (ICDR grade 1) means microaneurysms only. A microaneurysm is under 125 µm across, the ETDRS cut-off that separates it from a haemorrhage. A 45° fundus field covers roughly 13 mm of retina, so a 224 px image has about 58 µm per pixel, and coarser once the black border is excluded. At that size a microaneurysm covers about 2 pixels or fewer. RETFound-style pipelines run at 224×224 px, and the 2026 calibration benchmark of frozen encoders used that size [R16]. Missing mild DR matters for early detection and for setting screening intervals.

**What exists.**
- Zoom-in-Net (MICCAI 2017) already uses attention maps to pick suspicious regions and classifies them from high-resolution patches, with CNNs [R52]. Lesion-guided zooming by itself is therefore not new.
- TMIL splits high-resolution images into 224 px patches for multiple-instance learning, but with a transformer rather than a retinal foundation model [R29].
- A 2026 study found higher resolution helps microaneurysm segmentation but can hurt larger haemorrhages [R30].
- "From Canon to Nikon" found that higher input resolution does not consistently reduce cross-camera variation [R31].
- I did not find a study that measures how resolution limits foundation models on mild DR, or an efficient high-resolution adaptation designed for them.

**Contribution you could claim.**
1. A controlled measurement of how grade-0-vs-1 performance and microaneurysm localisation change with input resolution, across several retinal foundation models and a CNN.
2. A lesion-guided high-resolution adaptation that keeps most of the gain at a fraction of the compute.

Cite Zoom-in-Net and TMIL as prior art. Do not claim tiling or zooming as the novelty. Claim the measured resolution limit of foundation models, the efficient adaptation built for them, and the external validation on mild DR.

**Research questions.**
- RQ1: How do mild-DR sensitivity (at fixed specificity) and any-DR AUC change from 224 to 448, 672 and 896 px for RETFound, RETFound-Green [R43], DINOv2 and FLAIR, compared with EfficientNet at the same resolutions?
- RQ2: At each resolution, how much of the model's attribution falls on annotated microaneurysms?
- RQ3: Can lesion-guided tiling match full high-resolution fine-tuning at lower cost, and does the gain hold on external datasets?

**Method sketch.**
- Global branch: the foundation model on the whole image at 224 px.
- Candidate branch: a small U-Net trained on microaneurysm and haemorrhage masks (IDRiD, DDR, FGADR), or a training-free red-lesion filter, scores the image at about 1024 px and picks the top-K tiles (K = 4 to 16).
- Tile encoder: the same foundation model with LoRA encodes each selected tile at native resolution.
- Fusion: gated attention MIL over tiles, then cross-attention with the global token, then an ordinal head (for example CORN).
- Ablations: random vs. lesion-guided tiles; K; tile size; with and without the global view; frozen vs. LoRA; which data trained the candidate detector.

**Data.** EyePACS (Kaggle 2015), DDR, IDRiD, Messidor-2 with adjudicated grades, APTOS 2019, DeepDRiD. Lesion masks for localisation from MAPLES-DR [R44], IDRiD and DDR. Use the original high-resolution files and report each dataset's native resolution. EyePACS grade-1 labels are noisy, so measure mild-DR results on cleaner labels: Messidor-2 adjudicated grades, the FGADR grading set (1,000 images graded by six ophthalmologists) [R39] and MAPLES-DR re-grades.

**Metrics.** Grade-1 sensitivity at 90% specificity; AUC for any DR (grade ≥ 1) and referable DR (grade ≥ 2); QWK; ECE; microaneurysm pointing-game hit rate; GFLOPs, memory and latency. Patient-level bootstrap CIs and at least three seeds.

**Compute.** One 16–24 GB GPU is enough if you cache tile features and use LoRA.

**Risks.** Gains may be small for referable DR, where larger lesions dominate, so frame the paper around early DR. APTOS images vary in resolution and compression, so analyse per dataset. Foundation-model groups could publish something similar, so move quickly and post a preprint once results are solid.

**Pilot before committing (2–3 weeks).**
1. Fine-tune one foundation model (RETFound or DINOv2) with LoRA at 224 and 448 px, plus EfficientNet at 224 and 512 px, on EyePACS or DDR with a patient-level split.
2. Test grade 0 vs. grade 1 on Messidor-2 (adjudicated) and IDRiD.
3. Go ahead if the higher resolution clearly improves mild-DR sensitivity at fixed specificity, with non-overlapping patient-level bootstrap CIs. If it does not, the hypothesis is weak; switch to Gap B, which can reuse the saved outputs of these pilot models.

**Target journals.** Computers in Biology and Medicine first, then Computerized Medical Imaging and Graphics, Biomedical Signal Processing and Control or IEEE JBHI.

### Gap B: Certifying referral sensitivity at a new clinic

**Why it matters.** Screening programmes fix a referral threshold to meet a sensitivity target. At a new clinic both the camera (covariate shift) and the share of patients with referable DR (prevalence shift) change. Calibration does not transfer from tabletop to handheld cameras [R24], so the old threshold can lose sensitivity without anyone noticing.

**What exists.**
- A general workflow for prevalence shift in medical image classification (MICCAI 2023, with a 2025 journal version) [R32].
- Conformal risk control can bound the false-negative rate [R33]. RetinaGuard (Nov 2026) uses it to certify acceptance thresholds in retinal triage [R34], but the guarantee assumes calibration and deployment data are exchangeable.
- A 2026 preprint showed such certificates fail silently across imaging sites in retinal vessel segmentation [R35].
- Weighted conformal methods for covariate shift are an active statistics topic [R36].
- I did not find a DR-specific method that certifies referral sensitivity under combined camera and prevalence shift using few or no target labels.

**Contribution you could claim.** A label-efficient procedure that sets a new site's referral threshold so that sensitivity for referable DR stays above a target with a stated probability, plus a multi-site study of when that holds and when it breaks.

**Method sketch.**
- Estimate target prevalence from unlabelled images (black-box shift estimation, or maximum-likelihood EM with bias-corrected calibration).
- Estimate covariate-shift weights with a domain classifier on frozen features, with weight clipping.
- Combine both weights in a weighted conformal risk control step for the false-negative rate of "grade ≥ 2".
- Active calibration: choose which k target images (k ≤ 100) to send for labelling so the bound tightens fastest.
- Ordinal variant: control the risk of under-grading true grade ≥ 2 cases.

**Evaluation.**
- Every source→target pair in GDRBench (8 datasets) [R3] and BRSET→mBRSET [R24, R41].
- Resample each target to sweep referable prevalence from 5% to 50%.
- Over 1,000 resamples, report realised sensitivity, violation rate (should stay at or below δ), referral rate and specificity, and labels needed.
- Baselines: source threshold; temperature scaling; prevalence correction [R32]; unweighted conformal risk control; conformal risk control with k random target labels.

**Compute.** Minimal. It runs on saved model outputs, so any backbone works.

**Risks.** The label-shift assumption is violated when the camera changes. State the assumptions and measure how far the guarantee holds when they are violated. The statistics side moves fast, so the novelty has to come from the DR deployment problem and the multi-site evidence.

**Target journals.** Artificial Intelligence in Medicine, Computers in Biology and Medicine, IEEE JBHI.

### Gap C: Rule-auditable severe NPDR detection with the 4-2-1 rule

**Why it matters.** Severe NPDR or worse needs prompt referral, and severe NPDR is often among the worst-predicted grades. Clinicians define it by the 4-2-1 rule: any of more than 20 intraretinal haemorrhages in each of four quadrants, definite venous beading in two or more quadrants, or prominent IRMA in one or more quadrants [R37]. End-to-end classifiers do not say which criterion was met.

**What exists.**
- Automated feature-based grading following the UK grading scheme (Eye 2022) [R26].
- VLMs that describe lesion distribution per quadrant and generate reports (Dec 2025, Jun 2026) [R27, R38].
- Guideline-based concept reasoning in ProConMV [R28], and concept bottleneck models [R11].
- I found no model that checks each 4-2-1 criterion per quadrant, measures venous beading, and reports how often its grade is consistent with the rule.

**Method sketch.**
1. Anatomy: locate the optic disc and fovea, then split the image into four quadrants along the disc-fovea axis.
2. Haemorrhages: instance segmentation or a counting head trained on DDR, IDRiD and FGADR masks; count per quadrant.
3. IRMA and neovascularisation: segmentation trained on FGADR, which has 1,842 images with MA, HE, EX, SE, IRMA and NV masks [R39].
4. Venous beading: artery/vein segmentation (for example AutoMorph, or a model trained on RITE or LES-AV), then a beading index from calibre variation along vein centrelines, per quadrant.
5. Rule layer: differentiable soft logic with thresholds initialised at 20/2/1 and learnable; the output is the grade plus a "rule trace" showing which criterion fired in which quadrant.

**Evaluation.**
- Sensitivity at fixed specificity for grade ≥ 3; 5-grade QWK.
- Rule-consistency rate: how often a predicted grade 3 is backed by at least one satisfied criterion.
- Per-criterion accuracy where labels exist (haemorrhage counts against masks, IRMA against FGADR).
- Cross-dataset generalisation compared with end-to-end foundation models and concept bottleneck models.
- Criterion ablations, discussed against clinical evidence that the venous-beading criterion may be insensitive [R40].
- Optional but strong: an ophthalmologist rates 100 rule traces.

**Risks.** There are no public venous-beading labels; an ophthalmologist labelling 100–200 images solves this. A single 45° field does not show full ETDRS quadrants, so haemorrhage counts are underestimated. UWF images (DeepDRiD UWF subset, UWF4DR) are a natural extension.

**Target journals.** Computers in Biology and Medicine, IEEE JBHI, Medical Image Analysis if results are strong.

### Option D: A new local dataset

If you can partner with an eye hospital or diabetes clinic:
- Get ethics approval and a data-sharing licence, and de-identify images.
- Collect consecutive diabetic patients, two fields per eye, with at least two camera types (tabletop and handheld or smartphone).
- Use two independent graders plus adjudication for ICDR grade, DME and gradability.
- Publish a data descriptor (mBRSET is a good model [R41]) and an external-validation study of foundation models and top public models, with subgroup analysis.

This is the slowest route because of ethics approval, but new data from an under-represented population is hard to scoop.

## 4. What Q1 reviewers will check

- Patient-level splits. Random image-level splits leak fellow eyes; one audit measured 1.2 points of macro-AUC inflation from that alone [R42].
- At least two external test sets never used for tuning. GDRBench leave-one-domain-out is the usual protocol [R3].
- Current baselines: at least one retinal foundation model (RETFound, RETFound-Green, FLAIR, VisionFM), DINOv2, a strong CNN, and the newest 2025–2026 method in your sub-area.
- Clinically meaningful metrics: referable-DR AUC, sensitivity at fixed specificity, per-grade sensitivity, QWK, calibration (ECE, Brier score); patient-clustered bootstrap 95% CIs; at least three seeds; paired tests such as DeLong.
- Public code and weights; CLAIM (2024 update) and TRIPOD+AI checklists.
- A clinical co-author for label review and clinical framing.

## 5. Q1 journals (Scimago SJR 2025, best quartile Q1)

| Journal | SJR 2025 | Note |
|---|---|---|
| Medical Image Analysis [R45] | 3.430 | Very selective |
| IEEE Transactions on Medical Imaging [R46] | 2.501 | Very selective |
| Artificial Intelligence in Medicine [R47] | 1.659 | Good fit for Gap B |
| IEEE Journal of Biomedical and Health Informatics [R48] | 1.624 | |
| Computers in Biology and Medicine [R49] | 1.375 | Publishes many DR papers |
| Biomedical Signal Processing and Control [R50] | 1.336 | |
| Computerized Medical Imaging and Graphics [R51] | 1.246 | |

"Best quartile" means Q1 in at least one Scimago category. Check which list your university counts (Scimago or Clarivate JCR) and in which category, and confirm on scimagojr.com before submitting.

## 6. Keeping the novelty claim safe

Several papers above appeared in October–December 2026, so re-check before you start and again before you submit.

- Search Google Scholar, arXiv, medRxiv, Semantic Scholar and PubMed with combinations such as:
  - Gap A: "foundation model" + "diabetic retinopathy" + resolution / "high-resolution" / tiling / "multiple instance" / microaneurysm / mild
  - Gap B: "label shift" / "prevalence shift" / "conformal risk control" / "operating point" + "diabetic retinopathy" or fundus
  - Gap C: "4-2-1" / "venous beading" / IRMA / "feature-based grading" / quadrant + "deep learning"
- Read the closest 5–10 papers in full. Build a table (problem, data, method, evaluation) and write your difference in one sentence; that sentence becomes the core of your introduction.
- Set Google Scholar alerts for those queries.
- Once results are solid, post a preprint to timestamp the work, after checking the target journal's preprint policy.

## 7. References

- [R1] APTOS DR grading reproduction: https://github.com/devxsubh/aptos-dr-grading-reproduction
- [R2] Voets et al., reproduction study of the JAMA 2016 DR algorithm, PLOS One 2019: https://pmc.ncbi.nlm.nih.gov/articles/PMC6553744/
- [R3] Che et al., Towards Generalizable DR Grading in Unseen Domains (GDRNet): https://arxiv.org/abs/2307.04378 ; GDRBench: https://github.com/chehx/DGDR
- [R4] Chokuwa & Khan, Divergent Domains, Convergent Grading, WACV 2025: https://openaccess.thecvf.com/content/WACV2025/papers/Chokuwa_Divergent_Domains_Convergent_Grading_Enhancing_Generalization_in_Diabetic_Retinopathy_Grading_WACV_2025_paper.pdf
- [R5] Look at What Matters: lesion prototypes for domain-generalized DR grading: https://arxiv.org/abs/2611.33671
- [R6] CF-NODE, counterfactual test-time adaptation across five DR datasets: https://arxiv.org/abs/2610.22437
- [R7] Domain Adaptive DR Grading with Model Absence and Flowing Data, CVPR 2025: https://openaccess.thecvf.com/content/CVPR2025/html/Su_Domain_Adaptive_Diabetic_Retinopathy_Grading_with_Model_Absence_and_Flowing_CVPR_2025_paper.html
- [R8] Uncertainty-aware DR grading with ordinal conformal prediction, Diagnostics 2026: https://www.mdpi.com/2075-4418/16/16/2645
- [R9] Uncertainty-aware last-layer adaptation of RETFound under dataset shift: https://arxiv.org/abs/2607.02569
- [R10] Evidential deep learning for DR screening under domain shift, Sci Rep 2026: https://www.nature.com/articles/s41598-026-80320-8
- [R11] Mitigating domain shift in concept bottleneck models for DR grading: https://experts.arizona.edu/en/publications/mitigating-domain-shift-in-concept-bottleneck-models-for-diabetic/
- [R12] Lesion-aware explainable AI for DR grading: https://arxiv.org/abs/2611.19550
- [R13] Causal attribution for DR: https://arxiv.org/abs/2611.11547
- [R14] RetBench, MICCAI 2025: https://discovery.ucl.ac.uk/id/eprint/10220057/1/MICCAI25_RetBench___arxiv_.pdf
- [R15] FOCUS benchmark: https://arxiv.org/abs/2609.33158
- [R16] Calibration-focused benchmark of frozen foundation models for DR grading, Front Med 2026: https://www.frontiersin.org/journals/medicine/articles/10.3389/fmed.2026.1815982/full
- [R17] When do domain-specific foundation models justify their cost?: https://arxiv.org/abs/2511.22001
- [R18] FairVision: https://github.com/Harvard-Ophthalmology-AI-Lab/FairVision
- [R19] Equitable DR detection with fair adaptive scaling, TVST 2025: https://pmc.ncbi.nlm.nih.gov/articles/PMC12227025/
- [R20] OrthKD: https://arxiv.org/abs/2607.25545
- [R21] Knowledge distillation across teacher architectures for compact DR grading: https://arxiv.org/abs/2610.35961
- [R22] Fundus-R1: https://arxiv.org/abs/2604.08322
- [R23] RETINA-SAFE: https://arxiv.org/abs/2604.05348
- [R24] Discrimination transfers but calibration does not across fundus cameras, Sci Rep 2026: https://www.nature.com/articles/s41598-026-78618-8
- [R25] Deep learning and UWF imaging for DR and DME (UWF4DR data): https://arxiv.org/abs/2603.08235
- [R26] Automated feature-based grading and progression analysis of DR, Eye 2022: https://pmc.ncbi.nlm.nih.gov/articles/PMC8873224/
- [R27] HSQ-VLM, spatially constrained quadrant segmentation VLM: https://arxiv.org/abs/2606.14803
- [R28] ProConMV: https://openreview.net/pdf?id=4F4Ziv1d9G
- [R29] Transformer with multiple instance learning for DR classification (TMIL), IEEE 2024: https://ieeexplore.ieee.org/document/10384372
- [R30] Multi-resolution feature stem for DR lesion segmentation: https://arxiv.org/abs/2607.08679
- [R31] From Canon to Nikon: camera domain shift in retinal AI: https://arxiv.org/abs/2610.29104
- [R32] Godau et al., Deployment of image analysis algorithms under prevalence shifts, MICCAI 2023: https://arxiv.org/abs/2303.12540 ; journal version: https://pubmed.ncbi.nlm.nih.gov/40020420/
- [R33] Angelopoulos et al., Conformal Risk Control: https://arxiv.org/abs/2208.02814
- [R34] RetinaGuard, risk-controlled agentic triage: https://arxiv.org/abs/2611.10689
- [R35] Silent failure of conformal risk certificates under imaging-site shift: https://www.preprints.org/manuscript/202608.0758
- [R36] Example: weight clipping for conformal inference under covariate shift: https://arxiv.org/abs/2605.02072
- [R37] AAO Preferred Practice Pattern table (ICDR severity, 4-2-1 rule): https://www.aao.org/asset.axd?id=b465da67-9d41-4061-8d65-328b54310f03
- [R38] Quadrant segmentation VLM with few-shot adaptation: https://arxiv.org/abs/2512.22197
- [R39] FGADR dataset: https://github.com/csyizhou/FGADR-2842-Dataset
- [R40] Venous beading in two or more quadrants might not be a sensitive criterion for severe NPDR, Graefe's Arch 2018: https://pmc.ncbi.nlm.nih.gov/articles/PMC5956090/
- [R41] mBRSET, Scientific Data 2025: https://www.nature.com/articles/s41597-025-04627-3
- [R42] Eye-specific supervision and fellow-eye leakage audit: https://arxiv.org/abs/2611.39106
- [R43] RETFound-Green, Nature Communications 2025: https://www.nature.com/articles/s41467-025-62123-z
- [R44] MAPLES-DR, Scientific Data 2024: https://www.nature.com/articles/s41597-024-03739-6
- [R45] https://www.scimagojr.com/journalsearch.php?q=17271&tip=sid
- [R46] https://www.scimagojr.com/journalsearch.php?q=16733&tip=sid
- [R47] https://www.scimagojr.com/journalsearch.php?q=24140&tip=sid
- [R48] https://www.scimagojr.com/journalsearch.php?q=21100256982&tip=sid
- [R49] https://www.scimagojr.com/journalsearch.php?q=17957&tip=sid
- [R50] https://www.scimagojr.com/journalsearch.php?q=4700152237&tip=sid
- [R51] https://www.scimagojr.com/journalsearch.php?q=23607&tip=sid
- [R52] Wang et al., Zoom-in-Net: Deep Mining Lesions for Diabetic Retinopathy Detection, MICCAI 2017: https://arxiv.org/abs/1706.04372

*Content from the sources above was rephrased for compliance with licensing restrictions.*

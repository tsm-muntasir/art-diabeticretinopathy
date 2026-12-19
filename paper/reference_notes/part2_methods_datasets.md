# Part 2 reference notes (items 1–26)

## How these were checked

Every `web_fetch` request in this sandbox (Crossref API, DBLP, OpenAlex, Europe PMC, PubMed E-utilities, arXiv, nature.com) returned HTTP 403, and the shell has no outbound network. All fields were therefore checked against web-search snippets from authoritative pages: PubMed/PMC citation metadata, publisher landing pages (Elsevier, Springer, Nature, IEEE Xplore, RSNA, Cell Press), PMLR/NeurIPS/CVF proceedings, and official code repositories. A field appears in `part2.bib` only if I saw it on such a page; anything else is omitted and listed below.

Before submission, run one Crossref pass (`https://api.crossref.org/works/<DOI>`) from a machine with normal network access. The "Open items" list at the end says what to look at.

Status tags:
- **[VERIFIED]**: every field in the .bib entry was seen on an authoritative page.
- **[PARTIAL]**: the entry is real and its .bib fields are verified, but a requested detail or a field (usually pages) could not be confirmed.
- **[SECONDARY]**: a detail seen only on a secondary site (dataset re-hosts, blogs, GitHub READMEs). Re-check before quoting.

## Venue types (for picking journal sources in the literature review)

| Type | Keys |
|---|---|
| Journal article | quellec2017deep, shen2021interpretable, sahlsten2019deep, sabottke2020effect, campanella2019clinical, lu2021data, he2021cabnet, zhou2021benchmark, li2019diagnostic, porwal2020idrid, liu2022deepdrid, araujo2020dr, ayhan2020expert, leibig2017leveraging, cao2020rank, zhou2023foundation, engelmann2025training, yang2024novel |
| Conference paper | wang2017zoomin (MICCAI, LNCS), ilse2018attention (ICML, PMLR), raghu2019transfusion (NeurIPS), he2019rethinking (ICCV), che2023towards (MICCAI, LNCS) |
| Web resource (@misc) | aptos2019, kaggle2015dr, graham2015kaggle |

Journal quartiles (JCR/SJR) were not checked in this session. Check them before calling any source "Q1" in the manuscript; IEEE Access and Pattern Recognition Letters in particular differ by index and year.

## Key changes

- New key `yang2024novel` for item 23 (as requested).
- No other key changed: no first author or year differed from your descriptions.
- `graham2015kaggle` keeps its key but now cites the verified Kaggle blog interview instead of the report PDF (see item 26).

---

## 1. quellec2017deep [VERIFIED]

Quellec G, Charrière K, Boudi Y, Cochener B, Lamard M. Deep image mining for diabetic retinopathy screening. *Medical Image Analysis*. 2017;39:178–193. doi:10.1016/j.media.2017.04.012

- **Main finding:** A ConvNet trained only with image-level labels is made to produce pixel-level heatmaps, so one network both detects referable DR and localises lesions. Referable-DR detection reached Az = 0.954 on the Kaggle set and Az = 0.949 on e-ophtha.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/28511066/ (authors, volume, pages, DOI); https://arxiv.org/abs/1610.07086 (Az values).

## 2. wang2017zoomin [PARTIAL: input resolution and pages not verified]

Wang Z, Yin Y, Shi J, Fang W, Li H, Wang X. Zoom-in-Net: Deep Mining Lesions for Diabetic Retinopathy Detection. In: *Medical Image Computing and Computer Assisted Intervention – MICCAI 2017*. Lecture Notes in Computer Science, vol. 10435. Springer; 2017. doi:10.1007/978-3-319-66179-7_31

- **Main idea:** The network mimics a clinician zooming in. It is trained with image-level labels only, produces attention maps that highlight suspicious regions, and predicts the grade from both the whole image and high-resolution patches cropped from those regions. Clustering features at high-attention locations recovered clusters containing potential lesions. It beat the prior state of the art on EyePACS and Messidor. The split into a main network (M-Net), a gated attention network (A-Net) and a crop network (C-Net) comes from a secondary summary [SECONDARY: liner.com].
- **Image resolution: NOT VERIFIED.** The input size and patch size are in the Methods, which I could not open; the abstract only says "whole image and its high resolution suspicious patches".
- **Pages:** not confirmed, so `pages` is omitted (my unconfirmed recollection: 267–275).
- **Verified with:** https://link.springer.com/10.1007/978-3-319-66179-7_31 (title, venue, DOI); https://link.springer.com/book/10.1007/978-3-319-66179-7 (Part III = LNCS 10435); https://arxiv.org/abs/1706.04372 (authors, abstract).

## 3. shen2021interpretable [VERIFIED]

Shen Y, Wu N, Phang J, Park J, Liu K, Tyagi S, Heacock L, Kim SG, Moy L, Cho K, Geras KJ. An interpretable classifier for high-resolution breast cancer screening images utilizing weakly supervised localization. *Medical Image Analysis*. 2021;68:101908. doi:10.1016/j.media.2020.101908 (11 authors; the .bib lists the first 10 and "others")

- **Main finding:** GMIC runs a low-capacity, memory-efficient network over the whole mammogram to pick the most informative regions, then analyses those regions further. On the NYU Breast Cancer Screening Dataset (more than one million images) it reached AUC 0.93 for breasts with malignant findings, ran 4.1× faster than ResNet-34 at inference with 78.4% less GPU memory, and exceeded radiologist-level AUC by 0.11 in a reader study.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/33383334/ (all bibliographic fields); https://cbic.weill.cornell.edu/publications/interpretable-classifier-high-resolution-breast-cancer-screening-images-utilizing-weakly-supervised (numbers); https://github.com/nyukat/GMIC.

## 4. sahlsten2019deep [PARTIAL: the requested method details are NOT verified]

Sahlsten J, Jaskari J, Kivinen J, Turunen L, Jaanio E, Hietala K, Kaski K. Deep Learning Fundus Image Analysis for Diabetic Retinopathy and Macular Edema Grading. *Scientific Reports*. 2019;9(1):10750. doi:10.1038/s41598-019-47181-w

- **Verified finding:** The system detected referable DR as well as or better than earlier studies while training on less than a quarter as many images, which the authors attribute to the help of higher image resolutions. The paper also reports results for five screening and clinical grading scales for DR and macular edema. The university press summary says the model was more accurate when the training images were of higher quality and resolution.
- **NOT VERIFIED (you marked these IMPORTANT):** which input resolutions were compared, the backbone, whether it was ImageNet-pretrained, and the dataset size. The snippets only showed the abstract. Co-authors are from Digifundus Ltd. (Oulunsalo, Finland) and Central Finland Central Hospital, which suggests a Finnish screening dataset, but I did not see the data description. Do not state resolutions, backbone or pretraining for this paper until they are read from its Methods and Results (open access: https://pmc.ncbi.nlm.nih.gov/articles/PMC6656880/).
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/31341220/ and https://pmc.ncbi.nlm.nih.gov/articles/PMC6656880/ (all bibliographic fields, issue 1); https://arxiv.org/abs/1904.08764 (abstract); https://medicalxpress.com/news/2019-08-deep-diabetic-eye-diseases-accurately.html (press summary).

## 5. sabottke2020effect [VERIFIED]

Sabottke CF, Spieler BM. The Effect of Image Resolution on Deep Learning in Radiography. *Radiology: Artificial Intelligence*. 2020;2(1):e190015. doi:10.1148/ryai.2019190015

- **Main finding:** On the NIH chest radiograph dataset (112,120 images from 30,805 patients) with ResNet34 and DenseNet121, maximum AUCs for most binary findings (emphysema, cardiomegaly, hernia, edema, effusion, atelectasis, mass, nodule) occurred between 256×256 and 448×448 pixels. Going from 64×64 to 320×320 gave the largest fractional AUC gains for emphysema, cardiomegaly, hernia and pulmonary nodules.
- **Verified with:** https://pubs.rsna.org/doi/10.1148/ryai.2019190015 (DOI, data, findings); https://pubmed.ncbi.nlm.nih.gov/33937810/; https://pmc.ncbi.nlm.nih.gov/articles/PMC8017385/. Issue 2(1) is supported by the RSNA issue 2(1) listing and the accompanying editorial (Lakhani, 2020;2(1):e190177); the snippet did not show this article's own issue line.

## 6. campanella2019clinical [VERIFIED]

Campanella G, Hanna MG, Geneslaw L, Miraflor A, Werneck Krauss Silva V, Busam KJ, Brogi E, Reuter VE, Klimstra DS, Fuchs TJ. Clinical-grade computational pathology using weakly supervised deep learning on whole slide images. *Nature Medicine*. 2019;25(8):1301–1309. doi:10.1038/s41591-019-0508-1

- **Main finding:** A multiple-instance-learning system trained only on the slide-level diagnoses in pathology reports reached AUC above 0.98 for prostate cancer, basal cell carcinoma and breast cancer metastases to axillary lymph nodes. It was trained on 44,732 whole-slide images from 15,187 patients without data curation, and the authors estimate it could remove 65–75% of slides from pathologist review while keeping 100% sensitivity.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/31308507/ (all bibliographic fields). The AUC sentence comes from a quotation of the abstract (pulsar-kkaturi.tistory.com). The slide and patient counts and the 65–75% triage figure come from secondary summaries [SECONDARY: medium.com, GitHub Pathology-Wiki]; re-read the abstract before quoting them.

## 7. lu2021data [VERIFIED]

Lu MY, Williamson DFK, Chen TY, Chen RJ, Barbieri M, Mahmood F. Data-efficient and weakly supervised computational pathology on whole-slide images. *Nature Biomedical Engineering*. 2021;5(6):555–570. doi:10.1038/s41551-020-00682-w

- **Main finding:** CLAM (clustering-constrained-attention multiple-instance learning) needs only slide-level labels. It uses attention to find regions of high diagnostic value and instance-level clustering to refine the feature space. On renal cell carcinoma and non-small-cell lung cancer subtyping and lymph-node metastasis detection it localised known morphology without spatial labels, outperformed standard weakly supervised methods, and adapted to independent test cohorts, smartphone microscopy and varying tissue content. The abstract gives no headline AUC numbers.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/33649564/; https://dash.harvard.edu/entities/publication/d13f3eab-cdc8-44fb-bfc6-e674799471e3.

## 8. ilse2018attention [VERIFIED]

Ilse M, Tomczak JM, Welling M. Attention-based Deep Multiple Instance Learning. In: *Proceedings of the 35th International Conference on Machine Learning*. Proceedings of Machine Learning Research, vol. 80. PMLR; 2018. pp. 2127–2136.

- **Main finding:** MIL is posed as learning the Bernoulli distribution of the bag label, fully parameterised by neural networks. Fixed pooling operators (max, mean) are replaced by a trainable, permutation-invariant (gated) attention operator whose weights show which instances drive the bag prediction.
- **Verified with:** https://proceedings.mlr.press/v80/ilse18a.html; https://pure.uva.nl/ws/files/55344975/ilse18a.pdf (volume and pages). PMLR has no DOI, so `url` is used. Editors were not added.

## 9. he2021cabnet [VERIFIED]

He A, Li T, Li N, Wang K, Fu H. CABNet: Category Attention Block for Imbalanced Diabetic Retinopathy Grading. *IEEE Transactions on Medical Imaging*. 2021;40(1):143–153. doi:10.1109/TMI.2020.3023463

- **Main finding:** A Category Attention Block learns discriminative region-wise features for each DR grade and treats every grade equally, which targets class imbalance; a Global Attention Block is added alongside it. On three public datasets CABNet improved existing backbones with few extra parameters and gave state-of-the-art grading.
- **Verified with:** https://ieeexplore.ieee.org/document/9195035/ (abstract); https://pubmed.ncbi.nlm.nih.gov/32915731/ (DOI search hit); https://bioinformaticshome.com/db/tool/cabnet/ (40(1):143–153) [SECONDARY for volume, issue and pages]. The three datasets are not named in the snippets.

## 10. zhou2021benchmark [PARTIAL: pages not verified]

Zhou Y, Wang B, Huang L, Cui S, Shao L. A Benchmark for Studying Diabetic Retinopathy: Segmentation, Grading, and Transferability. *IEEE Transactions on Medical Imaging*. 2021;40(3). doi:10.1109/TMI.2020.3037771

- **Dataset and finding:** FGADR has 2,842 images: a Seg-set of 1,842 images with pixel-level lesion annotations (and image-level grades) and a Grade-set of 1,000 images with image-level labels from six board-certified ophthalmologists. The lesion types are microaneurysms (MA), haemorrhages (HE), hard exudates (EX), soft exudates (SE), intraretinal microvascular abnormalities (IRMA) and neovascularisation (NV). The paper sets three benchmark tasks: lesion segmentation, grading by joint classification and segmentation, and transfer learning to ocular multi-disease identification.
- **Pages:** not confirmed, so omitted (my unconfirmed recollection: 818–828). Volume 40 and issue 3 are inferred from the PubMed date (March 2021) and TMI's 2021 numbering (February 2021 = 40(2)); confirm with Crossref.
- **Verified with:** https://ieeexplore.ieee.org/document/9257400; https://arxiv.org/abs/2008.09772v2; https://github.com/csyizhou/FGADR (lesion list); https://pubmed.ncbi.nlm.nih.gov/33180722/ (DOI search hit).

## 11. li2019diagnostic [PARTIAL: dataset counts and split not verified]

Li T, Gao Y, Wang K, Guo S, Liu H, Kang H. Diagnostic assessment of deep learning algorithms for diabetic retinopathy screening. *Information Sciences*. 2019;501:511–522. doi:10.1016/j.ins.2019.06.011

- **Main contribution:** Introduces the DDR dataset for DR classification, lesion segmentation and lesion detection, and benchmarks deep learning models on these tasks.
- **Verified dataset facts:** images were collected from 147 hospitals in 23 Chinese provinces between 2016 and 2018 [SECONDARY: Ultralytics dataset card citing the paper]; 757 images carry lesion annotations for four lesion types (hard exudates, haemorrhages, microaneurysms, soft exudates) [SECONDARY: Ultralytics card; arXiv 2602.07301].
- **NOT VERIFIED:** the total number of images, the grading classes (including the ungradable class), and the official train/validation/test sizes. My unconfirmed recollection is 13,673 images, grades 0–4 plus an "ungradable" class, and a 6,835 / 2,733 / 4,105 split. Check the paper or https://github.com/nkicsl/DDR-dataset before using any of these numbers.
- **Verified with:** https://scholar.google.com/citations?user=9VDvuhUAAAAJ (volume, pages); https://github.com/nkicsl/DDR-dataset (author list, repository title, DOI suffix); DOI search for 10.1016/j.ins.2019.06.011 returning the paper's ResearchGate record.

## 12. porwal2020idrid [VERIFIED]

Porwal P, Pachade S, Kokare M, Deshmukh G, Son J, Bae W, Liu L, Wang J, Liu X, Gao L, et al. IDRiD: Diabetic Retinopathy – Segmentation and Grading Challenge. *Medical Image Analysis*. 2020;59:101561. doi:10.1016/j.media.2019.101561

- **Main finding and dataset:** Reports the ISBI 2018 challenge on lesion segmentation, optic disc and fovea detection, and DR/DME grading. The grading set has 516 images split 413 training / 103 test, each with DR and DME grades. Images are 4288×2848 pixels, taken with a Kowa VX-10α camera with a 50° field of view and centred near the macula.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/31671320/ (volume, article number); https://scispace.com/papers/idrid-diabetic-retinopathy-segmentation-and-grading-4f01iw80ob (author order, DOI); https://idrid.grand-challenge.org/Data/ (resolution, camera); https://www.medscape.com/medline/abstract/31671320 (ISBI 2018). The 516 total is from the grand-challenge text as reproduced by openmedlab; the 413/103 split is from a GitHub README describing the dataset files [SECONDARY].

## 13. liu2022deepdrid [VERIFIED]

Liu R, Wang X, Wu Q, Dai L, Fang X, Yan T, Son J, Tang S, Li J, Gao Z, et al. DeepDRiD: Diabetic Retinopathy—Grading and Image Quality Estimation Challenge. *Patterns*. 2022;3(6):100512. doi:10.1016/j.patter.2022.100512

- **Main finding:** The ISBI 2020 challenge released 2,000 regular fundus images (500 patients) and 256 ultra-widefield images (128 patients), all with quality and DR-grade labels, for three sub-challenges: dual-view DR grading, image-quality estimation, and ultra-widefield DR grading. It drew 34 submissions from 574 registrations, and the paper analyses the top three methods in each sub-challenge.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/35755875/ (all bibliographic fields, 26 authors); https://www.researchgate.net/publication/360750875 (numbers); https://github.com/deepdrdoc/DeepDRiD (sub-challenges).

## 14. araujo2020dr [VERIFIED]

Araújo T, Aresta G, Mendonça L, Penas S, Maia C, Carneiro Â, Mendonça AM, Campilho A. DR|GRADUATE: Uncertainty-aware deep learning-based diabetic retinopathy grading in eye fundus images. *Medical Image Analysis*. 2020;63:101715. doi:10.1016/j.media.2020.101715

- **Main finding:** A multiple-instance-learning grader with Gaussian sampling, designed around the ordinal nature of DR grades, outputs a grade, an explanation map and a prediction uncertainty while training on image-level labels only. Trained on the Kaggle set, it reached quadratic-weighted kappa between 0.71 and 0.84 on five datasets, and kappa was higher for images with low predicted uncertainty.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/32434128/ (volume, article number); https://arxiv.org/abs/1910.11777v2 (abstract); https://ar5iv.labs.arxiv.org/html/1910.11777 (author list). A DOI search for 10.1016/j.media.2020.101715 returned this paper.

## 15. ayhan2020expert [VERIFIED]

Ayhan MS, Kühlewein L, Aliyeva G, Inhoffen W, Ziemssen F, Berens P. Expert-validated estimation of diagnostic uncertainty for deep neural networks in diabetic retinopathy detection. *Medical Image Analysis*. 2020;64:101724. doi:10.1016/j.media.2020.101724

- **Main finding:** Test-time data augmentation gives a well-calibrated estimate of a DR network's diagnostic uncertainty, and experienced physicians independently found the high-uncertainty cases hard to grade.
- **Verified with:** https://unpaywall.org/10.1016%2FJ.MEDIA.2020.101724 (DOI); https://www.medscape.com/medline/abstract/32497870 (abstract, PMID 32497870); https://www.medrxiv.org/content/10.1101/19002154v1 (author names). Volume 64 is inferred from the adjacent PMID 32497871 (Med Image Anal 2020 Aug;64:101727) plus the article-number DOI; confirm with Crossref.

## 16. leibig2017leveraging [VERIFIED]

Leibig C, Allken V, Ayhan MS, Berens P, Wahl S. Leveraging uncertainty information from deep neural networks for disease detection. *Scientific Reports*. 2017;7(1):17816. doi:10.1038/s41598-017-17876-z

- **Main finding:** Dropout-based Bayesian uncertainty estimates for DR detection from fundus images captured uncertainty better than simpler alternatives, and referring uncertain cases for further review improved diagnostic performance. The abstract snippets gave no headline numbers.
- **Verified with:** https://pmc.ncbi.nlm.nih.gov/articles/PMC5736701/; https://pubmed.ncbi.nlm.nih.gov/29259224/ (issue 1).

## 17. cao2020rank [VERIFIED]

Cao W, Mirjalili V, Raschka S. Rank consistent ordinal regression for neural networks with application to age estimation. *Pattern Recognition Letters*. 2020;140:325–331. doi:10.1016/j.patrec.2020.11.008

- **Main finding:** CORAL (COnsistent RAnk Logits) gives any deep classifier rank-monotonic outputs with consistent confidence scores, backed by theoretical guarantees, for ordinal regression. On several face-image age-estimation datasets it substantially reduced prediction error compared with the reference ordinal-regression network.
- **Verified with:** https://github.com/Raschka-research-group/coral-cnn (venue, DOI); https://github.com/nzysoft/coral_pytorch (140:325–331); https://arxiv.org/abs/1901.07884.

## 18. zhou2023foundation [PARTIAL: input size from a secondary source]

Zhou Y, Chia MA, Wagner SK, Ayhan MS, Williamson DJ, Struyven RR, Liu T, Xu M, Lozano MG, Woodward-Court P, et al. A foundation model for generalizable disease detection from retinal images. *Nature*. 2023;622(7981):156–163. doi:10.1038/s41586-023-06555-x

- **Main finding:** RETFound is pretrained with self-supervised learning (a masked autoencoder) on 1.6 million unlabelled retinal images and then adapted to labelled tasks. It outperformed comparison models in diagnosing and predicting sight-threatening eye diseases and in predicting incident systemic disorders such as heart failure and myocardial infarction, with fewer labelled data.
- **Pretraining data:** 1.6 million images [VERIFIED, abstract]. The split into colour fundus photographs and OCT scans was NOT verified (my unconfirmed recollection: about 904k CFP and 736k OCT).
- **Input resolution:** 224×224 with 16×16 patches, according to a third-party Hugging Face copy of the weights [SECONDARY]; not seen in the paper text.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/37704728/ (all fields, author order); https://www.medscape.com/medline/abstract/37704728 (abstract); https://github.com/Cambridge-Vision-Technology/RETFound_MAE (MAE basis); https://huggingface.co/iszt/RETFound_mae_meh (224×224).

## 19. engelmann2025training [VERIFIED]

Engelmann J, Bernabeu MO. Training a high-performance retinal foundation model with half-the-data and 400 times less compute. *Nature Communications*. 2025;16(1):6862. doi:10.1038/s41467-025-62123-z

- **Main finding:** RETFound-Green uses a Token Reconstruction objective and was trained on 75,000 publicly available images with about 400 times less compute: an estimated training cost under $100, against about $10,000 for RETFound-MEH and $14,000 for DERETFound. It downloads 14× faster, computes embeddings 2.7× faster and needs 2.6× less storage, yet was best on 68 of 119 comparisons on datasets from Brazil, India and China (DERETFound 21, RETFound-MEH 13).
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/40715051/ (all fields); https://www.nature.com/articles/s41467-025-62123-z; https://arxiv.org/abs/2405.00117 (numbers). The numbers come from the later arXiv version with the same title; check them against the published abstract before quoting.

## 20. raghu2019transfusion [VERIFIED; no pages available]

Raghu M, Zhang C, Kleinberg J, Bengio S. Transfusion: Understanding Transfer Learning for Medical Imaging. In: *Advances in Neural Information Processing Systems 32 (NeurIPS 2019)*; 2019.

- **Main finding (pretraining vs. from scratch):** On two large-scale medical imaging tasks, ImageNet transfer gave little performance benefit over random initialisation, and small lightweight CNNs performed comparably to standard ImageNet architectures. Some of the apparent effect of transfer comes from the over-parameterisation of standard models rather than feature reuse. Pretraining mainly sped up convergence, and much of that speed-up was recovered by initialising with only the mean and variance of the pretrained weights. Pretrained and randomly initialised models were similar in their higher layers.
- **Verified with:** https://proceedings.neurips.cc/paper_files/paper/2019/hash/eb1e78328c46506b46a4ac4a1e378b91-Abstract.html (venue, abstract); https://arxiv.org/abs/1902.07208v1 (convergence and weight-statistics results). NeurIPS has no DOI and the proceedings page lists no page numbers, so `url` is used and `pages` is omitted.

## 21. he2019rethinking [VERIFIED]

He K, Girshick R, Dollár P. Rethinking ImageNet Pre-Training. In: *Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV)*. IEEE; 2019. pp. 4918–4927. doi:10.1109/ICCV.2019.00502

- **Main finding:** Standard detection and instance-segmentation models trained from random initialisation on COCO were competitive with ImageNet-pretrained ones. Pre-training sped up convergence early in training but did not necessarily regularise or raise final accuracy, and a from-scratch detector reached 50.9 AP on COCO without external data.
- **Verified with:** https://openaccess.thecvf.com/content_ICCV_2019/papers/He_Rethinking_ImageNet_Pre-Training_ICCV_2019_paper.pdf; https://unpaywall.org/10.1109%2FICCV.2019.00502 (DOI); https://arxiv.org/abs/1811.08883 (50.9 AP). Pages come from a secondary citation [SECONDARY: GitHub README]; confirm on the CVF page.

## 22. che2023towards [PARTIAL: pages not verified]

Che H, Cheng Y, Jin H, Chen H. Towards Generalizable Diabetic Retinopathy Grading in Unseen Domains. In: *Medical Image Computing and Computer Assisted Intervention – MICCAI 2023*. Lecture Notes in Computer Science, vol. 14224. Springer; 2023. doi:10.1007/978-3-031-43904-9_42

- **Main finding:** The paper argues DR grading models fail in unseen domains because of three problems: visual and degradation style shifts, diversity of diagnostic patterns, and data imbalance. GDRNet addresses them with fundus visual-artifact augmentation (FundusAug), a dynamic hybrid-supervised loss (DahLoss) and domain-class-aware re-balancing (DCR). The accompanying GDRBench evaluates domain generalisation on eight public datasets: APTOS, DeepDR, FGADR, IDRiD, Messidor, RLDR, DDR and EyePACS.
- **Note:** the chapter is in Part V of the proceedings (ISBN prefix 978-3-031-43904-9, LNCS 14224).
- **Pages:** not confirmed, so omitted.
- **Verified with:** https://link.springer.com/chapter/10.1007/978-3-031-43904-9_42 (venue, DOI); https://link.springer.com/book/10.1007/978-3-031-43904-9 (Part V) and a chapter of that book showing LNCS volume 14224; https://arxiv.org/abs/2307.04378 (authors, abstract); https://github.com/chehx/DGDR/blob/main/GDRBench/README.md (benchmark datasets).

## 23. yang2024novel (new key) [VERIFIED]

Yang Y, Cai Z, Qiu S, Xu P. A Novel Transformer Model With Multiple Instance Learning for Diabetic Retinopathy Classification. *IEEE Access*. 2024;12:6768–6776. doi:10.1109/ACCESS.2024.3351473 (IEEE Xplore document 10384372)

- **Main finding:** TMIL splits each high-resolution fundus image into 224×224 patches, treats them as instances of a multiple-instance bag, and classifies the bag with a Transformer. On APTOS and Messidor-1 it classified better than feeding the high-resolution image directly into a ViT and cut inference time by 62%.
- **Differences from your description:** the venue is a journal (IEEE Access), and the title contains "Model" ("A Novel Transformer Model With Multiple Instance Learning ...").
- **Verified with:** https://ieeexplore.ieee.org/document/10384372 (title, abstract, 2024); https://github.com/CNMaxYang/TMIL (authors, volume, pages, DOI). Full given names from OpenAlex ("Yaoming Yang, Zhili Cai, et al.") and the same group's PLoS One 2024 paper (Yaoming Yang, Zhili Cai, Shuxia Qiu, Peng Xu; China Jiliang University).

## 24. aptos2019 [VERIFIED as a web resource; counts SECONDARY]

Asia Pacific Tele-Ophthalmology Society. APTOS 2019 Blindness Detection [Kaggle competition]. 2019. https://www.kaggle.com/c/aptos2019-blindness-detection

- **Facts:** 3,662 labelled training images collected by Aravind Eye Hospital, India [SECONDARY: Kaggle re-upload at https://www.kaggle.com/datasets/mariaherrerot/aptos2019 and several GitHub READMEs]. Images are graded 0–4 on the International Clinical DR scale: 0 No DR, 1 Mild, 2 Moderate, 3 Severe, 4 Proliferative DR [SECONDARY: https://github.com/filipmu/Kaggle-APTOS-2019-Blindness quoting the competition data page]. The test-set size was NOT verified.
- The competition page itself returned 403 and was not read.

## 25. kaggle2015dr [VERIFIED as a web resource; counts SECONDARY]

California Healthcare Foundation. Diabetic Retinopathy Detection [Kaggle competition; images provided by EyePACS]. 2015. https://www.kaggle.com/c/diabetic-retinopathy-detection

- **Facts:** The California Healthcare Foundation ran the challenge in partnership with EyePACS, with a $50,000 grand prize. The competition ran from 17 February to 28 July 2015 [SECONDARY: Kaggle dataset re-upload]. The training set has 35,126 labelled images graded 0–4 [SECONDARY: Kaggle dataset pages and notebooks, GitHub, arXiv 2612.00338]. The private leaderboard used about 80% of the test data, and Huang et al. use a 42,670-image EyePACS test set. The total test-set size (often given as 53,576) was NOT verified.
- **Verified with:** https://www.reviewofoptometry.com/article/ai-detects-retinopathy-in-diabetics (CHCF, EyePACS, prize); https://www.kaggle.com/c/diabetic-retinopathy-detection/leaderboard (80% note); https://www.kaggle.com/datasets/berinaniesh/diabetic-retinopathy-detection (dates); https://arxiv.org/pdf/2110.14160 (42,670).

## 26. graham2015kaggle [PARTIAL: report PDF not verified; blog interview cited instead]

Graham B. Diabetic Retinopathy Winner's Interview: 1st place, Ben Graham. *No Free Hunch* (Kaggle blog). 9 September 2015. http://blog.kaggle.com/2015/09/09/diabetic-retinopathy-winners-interview-1st-place-ben-graham/

- **Preprocessing (verified, Graham's own description in the interview):** images were first scaled to a given radius, then the local average colour was subtracted to reduce differences in lighting. The TensorFlow Datasets re-implementation of the winner's preprocessing also crops each image to 90% of the radius (https://github.com/tensorflow/datasets/blob/master/tensorflow_datasets/image_classification/diabetic_retinopathy_detection.py). A radius of about 300 pixels is given only by a secondary blog [SECONDARY: medium.com].
- **Network input resolution:** NOT verified.
- **Report PDF:** NOT verified. The only competition-report PDF the search engine indexes is https://storage.googleapis.com/kaggle-forum-message-attachments/88693/2797/report.pdf, described as "a competition report for the Kaggle Diabetic Retinopathy Detection competition", but I could not confirm that it is Graham's, so it is not used. If you open it and it is his, change the entry to `title = {Kaggle Diabetic Retinopathy Detection competition report}` with that URL.
- **Author field:** the interview is published on Kaggle's blog, but the text is Graham's first-person account, so `author = {Graham, Ben}`.

---

## Open items to re-check (Crossref or full text)

1. sahlsten2019deep: input resolutions compared, backbone, ImageNet pretraining, dataset size (Methods and Results, PMC6656880).
2. wang2017zoomin: input and patch resolution; pages.
3. li2019diagnostic: total image count, grading classes including ungradable, official split.
4. zhou2021benchmark: pages; confirm volume 40, issue 3.
5. che2023towards: pages.
6. zhou2023foundation: fundus/OCT split of the 1.6 million images; input size from the paper itself.
7. ayhan2020expert: confirm volume 64. sabottke2020effect: confirm issue 2(1).
8. campanella2019clinical: 44,732 slides / 15,187 patients and the 65–75% triage figure from the abstract.
9. he2021cabnet and he2019rethinking: page ranges came from secondary citations.
10. engelmann2025training: check the quoted numbers against the published abstract.
11. aptos2019 and kaggle2015dr: official image counts, including test-set sizes, from the Kaggle data pages.
12. graham2015kaggle: authorship of the report PDF and the network input resolution.

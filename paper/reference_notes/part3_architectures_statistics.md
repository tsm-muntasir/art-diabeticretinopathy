# Reference verification notes: part 3

Checked on 2026-12-19. The BibTeX entries are in `paper_refs/part3.bib`, and the keys are the ones you supplied. No key had to change.

## How the checks were done (read this first)

- `web_fetch` returned HTTP 403 for every source tried: the Crossref API, DBLP API, OpenAlex, CVF open access, PMLR, PubMed E-utilities, the arXiv API, the Zenodo API and Elsevier. The shell has no network access.
- Every field was therefore checked against web-search snippets from the pages listed under each item: publisher, proceedings, PubMed/PMC or the authors' own repositories.
- Confidence markers used below:
  - **verified**: the value appears in a snippet from the publisher, proceedings, PubMed/PMC or an official project file.
  - **indirect**: a search for the exact value (for example, the DOI string) returns this paper's record, but no snippet shows the value beside the title.
  - **secondary**: the value appears only in another work's reference list or in a third-party page.
  - **omitted**: not found; left out of the `.bib` file.
- Anything not marked otherwise is verified.

## Summary

| # | Key | Venue type | Gaps / flags |
|---|-----|-----------|--------------|
| 1 | he2016deep | conference (CVPR) | pages and DOI secondary but consistent across several citations |
| 2 | liu2022convnet | conference (CVPR) | DOI indirect |
| 3 | woo2023convnextv2 | conference (CVPR) | none |
| 4 | vasu2023fastvit | conference (ICCV) | pages follow IEEE Xplore pagination (see note) |
| 5 | qin2024mobilenetv4 | conference (ECCV, LNCS) | none |
| 6 | wang2024repvit | conference (CVPR) | pages omitted; DOI indirect |
| 7 | yu2024inceptionnext | conference (CVPR) | pages omitted; DOI secondary |
| 8 | yu2025mambaout | conference (CVPR 2025) | pages and DOI omitted (CVF URL given) |
| 9 | tan2021efficientnetv2 | conference (ICML, PMLR) | pages secondary |
| 10 | dosovitskiy2021image | conference (ICLR) | ICLR has no DOI or pages |
| 11 | loshchilov2019decoupled | conference (ICLR) | ICLR has no DOI or pages |
| 12 | loshchilov2017sgdr | conference (ICLR) | ICLR has no DOI or pages |
| 13 | micikevicius2018mixed | conference (ICLR) | author order note |
| 14 | huang2016deep | conference (ECCV, LNCS) | pages secondary |
| 15 | chen2016training | preprint (arXiv) | arXiv DOI follows arXiv's fixed scheme |
| 16 | paszke2019pytorch | conference (NeurIPS) | pages from the official PyTorch citation file |
| 17 | wightman2019timm | software | none |
| 18 | cohen1968weighted | journal | title differs from your draft (see note) |
| 19 | guo2017calibration | conference (ICML, PMLR) | none |
| 20 | field2007bootstrapping | journal | none |
| 21 | efron1993introduction | book | DOI omitted |
| 22 | varoquaux2022machine | journal | none |
| 23 | roberts2021common | journal | none |
| 24 | tejani2024claim | journal | none |
| 25 | collins2024tripod | journal | a correction notice exists |
| 26 | godau2025navigating | journal | none |
| 27 | voets2019reproduction | journal | none |
| 28 | lepetit2024maples | journal | none |
| 29 | wu2025portable | journal | none |

For the literature review, the journal articles in this part are items 18, 20 and 22–29. The rest are conference papers, a preprint, a book and software. Journal quartiles (JCR/SJR) were **not** checked.

---

## Items

### 1. he2016deep
- **Citation:** He K, Zhang X, Ren S, Sun J. Deep residual learning for image recognition. In: *Proceedings of the IEEE Conference on Computer Vision and Pattern Recognition (CVPR)*; 2016. pp. 770–778. doi:10.1109/CVPR.2016.90
- **Main point:** Layers learn residual functions through identity shortcut connections, which makes much deeper networks trainable; residual nets took first place in the ILSVRC 2015 classification task.
- **Verified with:** https://openaccess.thecvf.com/content_cvpr_2016/html/He_Deep_Residual_Learning_CVPR_2016_paper.html and https://ieeexplore.ieee.org/document/7780459
- **Notes:** Pages and DOI are **secondary**. They come from IEEE-format citations (an IEEE Xplore citation export reproduced on GitHub, and an arXiv reference list), and all agree.

### 2. liu2022convnet
- **Citation:** Liu Z, Mao H, Wu C-Y, Feichtenhofer C, Darrell T, Xie S. A ConvNet for the 2020s. In: *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*; 2022. pp. 11976–11986. doi:10.1109/CVPR52688.2022.01167
- **Main point:** Modernizing a standard ResNet step by step toward vision-Transformer design choices produces ConvNeXt, a pure ConvNet family that matches or beats Swin Transformers (87.8% ImageNet top-1).
- **Verified with:** https://openaccess.thecvf.com/content/CVPR2022/html/Liu_A_ConvNet_for_the_2020s_CVPR_2022_paper.html (authors, venue) and https://ieeexplore.ieee.org/document/9879745/
- **Notes:** Pages follow the CVF pagination, which several CVF-style citations confirm. The DOI is **indirect**: searching the exact DOI string returns this paper's IEEE Xplore, Princeton and ResearchGate records. I did not check whether IEEE Xplore paginates differently from CVF.

### 3. woo2023convnextv2
- **Citation:** Woo S, Debnath S, Hu R, Chen X, Liu Z, Kweon IS, Xie S. ConvNeXt V2: co-designing and scaling ConvNets with masked autoencoders. In: *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*; 2023. pp. 16133–16142. doi:10.1109/CVPR52729.2023.01548
- **Main point:** A fully convolutional masked autoencoder (FCMAE) combined with a new Global Response Normalization layer gives ConvNeXt V2. These models improve pure ConvNets on ImageNet classification, COCO detection and ADE20K segmentation.
- **Verified with:** https://openaccess.thecvf.com/content/CVPR2023/html/Woo_ConvNeXt_V2_Co-Designing_and_Scaling_ConvNets_With_Masked_Autoencoders_CVPR_2023_paper.html (the page shows "pp. 16133-16142"), https://unpaywall.org/10.1109%2FCVPR52729.2023.01548 (the DOI resolves to this paper's author list) and https://ieeexplore.ieee.org/document/10205236

### 4. vasu2023fastvit
- **Citation:** Vasu PKA, Gabriel J, Zhu J, Tuzel O, Ranjan A. FastViT: a fast hybrid vision transformer using structural reparameterization. In: *Proceedings of the IEEE/CVF International Conference on Computer Vision (ICCV)*; 2023. pp. 5762–5772. doi:10.1109/ICCV51070.2023.00532
- **Main point:** FastViT is a hybrid vision transformer. Its RepMixer token mixer uses structural reparameterization to remove skip connections at inference, which gives a better latency–accuracy trade-off on mobile and desktop GPUs.
- **Verified with:** https://openaccess.thecvf.com/content/ICCV2023/html/Vasu_FastViT_A_Fast_Hybrid_Vision_Transformer_Using_Structural_Reparameterization_ICCV_2023_paper.html (authors, venue), https://www.researchgate.net/publication/377426449_FastViT_A_Fast_Hybrid_Vision_Transformer_using_Structural_Reparameterization (IEEE metadata: first page 5762, last page 5772, DOI) and https://unpaywall.org/10.1109%2FICCV51070.2023.00532
- **Notes:** The pages are the **IEEE Xplore** pagination, chosen to match the DOI. The CVF open-access copy may use a different page range; check it if you cite that copy.

### 5. qin2024mobilenetv4
- **Citation:** Qin D, Leichner C, Delakis M, Fornoni M, Luo S, Yang F, Wang W, Banbury C, Ye C, Akin B, et al. MobileNetV4: universal models for the mobile ecosystem. In: *Computer Vision – ECCV 2024, Proceedings, Part XL*. Lecture Notes in Computer Science, vol. 15098. Cham: Springer; 2024. pp. 78–96. doi:10.1007/978-3-031-73661-2_5
- **Main point:** MobileNetV4 combines the Universal Inverted Bottleneck block, Mobile MQA attention and a refined NAS recipe. The resulting models are mostly Pareto-optimal across mobile CPUs, DSPs, GPUs and accelerators such as the Apple Neural Engine and EdgeTPU.
- **Verified with:** https://link.springer.com/10.1007/978-3-031-73661-2_5 (all 14 authors, Springer Cham, pp. 78–96, first online 10 November 2024) and https://link-hkg.springer.com/book/10.1007/978-3-031-73661-2 (Part XL, LNCS volume 15098)

### 6. wang2024repvit
- **Citation:** Wang A, Chen H, Lin Z, Han J, Ding G. RepViT: revisiting mobile CNN from ViT perspective. In: *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*; 2024. doi:10.1109/CVPR52733.2024.01506
- **Main point:** Adding the efficient design choices of lightweight ViTs to MobileNetV3, one at a time, yields RepViT. This pure lightweight CNN exceeds 80% ImageNet top-1 accuracy at about 1.0 ms latency on an iPhone 12.
- **Verified with:** https://openaccess.thecvf.com/content/CVPR2024/html/Wang_RepViT_Revisiting_Mobile_CNN_From_ViT_Perspective_CVPR_2024_paper.html and https://cvpr.thecvf.com/media/cvpr-2024/Slides/29201_R1Co4wg.pdf (authors)
- **Notes:** **Pages omitted**, because no snippet showed them. The DOI is **indirect**: an exact-DOI search returns the ResearchGate record of the IEEE version. IEEE Xplore spells the title "Rep ViT: …"; the CVF title is used here.

### 7. yu2024inceptionnext
- **Citation:** Yu W, Zhou P, Yan S, Wang X. InceptionNeXt: when Inception meets ConvNeXt. In: *Proceedings of the IEEE/CVF Conference on Computer Vision and Pattern Recognition (CVPR)*; 2024. doi:10.1109/CVPR52733.2024.00542
- **Main point:** Large-kernel depthwise convolution is split into four parallel branches: a small square kernel, two orthogonal band kernels and an identity path. The resulting InceptionNeXt-T trains about 1.6× faster than ConvNeXt-T and is slightly more accurate on ImageNet-1K.
- **Verified with:** https://openaccess.thecvf.com/content/CVPR2024/papers/Yu_InceptionNeXt_When_Inception_Meets_ConvNeXt_CVPR_2024_paper.pdf (authors, venue) and https://www.opentrain.ai/papers/inceptionnext-when-inception-meets-convnext--doi-10.1109_cvpr52733.2024.00542/ (the DOI appears next to the title, but this is a **secondary** index)
- **Notes:** **Pages omitted.**

### 8. yu2025mambaout
- **Citation:** Yu W, Wang X. MambaOut: do we really need Mamba for vision? In: *Proceedings of the Computer Vision and Pattern Recognition Conference (CVPR)*; 2025.
- **Main point:** Mamba's state-space token mixer suits long-sequence, autoregressive tasks but is unnecessary for ImageNet classification. MambaOut models, built from Gated CNN blocks without the SSM, beat all visual Mamba models on that task.
- **Verified with:** https://openaccess.thecvf.com/content/CVPR2025/html/Yu_MambaOut_Do_We_Really_Need_Mamba_for_Vision_CVPR_2025_paper.html and https://github.com/yuweihao/MambaOut (the authors label it CVPR 2025)
- **Notes:** The venue and year are confirmed as **CVPR 2025**, so the key is unchanged. From 2025, CVF titles its proceedings "Proceedings of the Computer Vision and Pattern Recognition Conference (CVPR)", as confirmed in the CVPR 2025 BibTeX listings. **Pages and the IEEE DOI are omitted** because neither was found. The CVF URL is given instead.

### 9. tan2021efficientnetv2
- **Citation:** Tan M, Le Q. EfficientNetV2: smaller models and faster training. In: *Proceedings of the 38th International Conference on Machine Learning*. Proceedings of Machine Learning Research, vol. 139. PMLR; 2021. pp. 10096–10106.
- **Main point:** Training-aware NAS and scaling over a search space that adds Fused-MBConv, plus progressive learning that raises image size and regularization together, give EfficientNetV2 models that train much faster and are up to 6.8× smaller.
- **Verified with:** https://proceedings.mlr.press/v139/tan21a.html and https://proceedings.mlr.press/v139/ (volume 139 = 38th ICML, 18–24 July 2021)
- **Notes:** Pages are **secondary**. They appear in a third-party citation, because the PMLR snippet did not show the page line. There is no DOI.

### 10. dosovitskiy2021image
- **Citation:** Dosovitskiy A, Beyer L, Kolesnikov A, Weissenborn D, Zhai X, Unterthiner T, Dehghani M, Minderer M, Heigold G, Gelly S, et al. An image is worth 16x16 words: transformers for image recognition at scale. In: *International Conference on Learning Representations (ICLR)*; 2021.
- **Main point:** A plain Transformer applied to sequences of image patches (ViT) matches or beats strong CNNs on image classification when pre-trained on large datasets, and it needs less pre-training compute.
- **Verified with:** https://openreview.net/forum?id=YicbFdNTTy (the author list of 12 is on the paper PDF)

### 11. loshchilov2019decoupled
- **Citation:** Loshchilov I, Hutter F. Decoupled weight decay regularization. In: *International Conference on Learning Representations (ICLR)*; 2019.
- **Main point:** L2 regularization and weight decay are equivalent for plain SGD but not for adaptive methods such as Adam. Decoupling weight decay from the gradient update (AdamW) restores the intended regularization and improves generalization.
- **Verified with:** https://openreview.net/forum?id=Bkg6RiCqY7 and https://iclr.cc/virtual/2019/poster/935

### 12. loshchilov2017sgdr
- **Citation:** Loshchilov I, Hutter F. SGDR: stochastic gradient descent with warm restarts. In: *International Conference on Learning Representations (ICLR)*; 2017.
- **Main point:** Periodic warm restarts of SGD, with the learning rate annealed along a cosine within each cycle, improve anytime performance. The method reached 3.14% and 16.21% test error on CIFAR-10 and CIFAR-100.
- **Verified with:** https://openreview.net/forum?id=Skq89Scxx

### 13. micikevicius2018mixed
- **Citation:** Micikevicius P, Narang S, Alben J, Diamos G, Elsen E, Garcia D, Ginsburg B, Houston M, Kuchaiev O, Venkatesh G, et al. Mixed precision training. In: *International Conference on Learning Representations (ICLR)*; 2018.
- **Main point:** Weights, activations and gradients are stored in IEEE half precision, with an FP32 master copy of the weights and loss scaling. This roughly halves memory and speeds up arithmetic on recent GPUs without losing accuracy.
- **Verified with:** https://openreview.net/forum?id=r1gs9JgRZ, https://iclr.cc/virtual/2018/poster/288 and https://ui.adsabs.harvard.edu/abs/2017arXiv171003740M/abstract (the full ordered list of 11 authors)
- **Notes:** The PDF prints the Baidu and NVIDIA authors in two separate blocks, so copied author orders vary. The order used here is the arXiv/ADS metadata order, with Micikevicius first.

### 14. huang2016deep
- **Citation:** Huang G, Sun Y, Liu Z, Sedra D, Weinberger KQ. Deep networks with stochastic depth. In: *Computer Vision – ECCV 2016, Proceedings, Part IV*. Lecture Notes in Computer Science, vol. 9908. Cham: Springer; 2016. pp. 646–661. doi:10.1007/978-3-319-46493-0_39
- **Main point:** Whole residual blocks are dropped at random during training and bypassed through the identity, so short networks are trained and deep ones are used at test time. This cuts training time, lowers test error and allows ResNets beyond 1,200 layers.
- **Verified with:** https://link.springer.com/chapter/10.1007/978-3-319-46493-0_39 (chapter in Computer Vision – ECCV 2016), https://link.springer.com/book/10.1007/978-3-319-46493-0 (Part IV) and a sibling chapter page in the same book showing LNCS volume 9908
- **Notes:** Pages are **secondary**. They come from a citation that reproduces the Springer record (editors Leibe, Matas, Sebe, Welling).

### 15. chen2016training
- **Citation:** Chen T, Xu B, Zhang C, Guestrin C. Training deep nets with sublinear memory cost. arXiv:1604.06174 [preprint]; 2016. doi:10.48550/arXiv.1604.06174
- **Main point:** Gradient checkpointing (recomputing intermediate activations) trains an n-layer network with O(√n) memory at the cost of one extra forward pass per mini-batch.
- **Verified with:** https://arxiv.org/abs/1604.06174
- **Notes:** The arXiv ID is 1604.06174. The DOI follows arXiv's fixed DataCite scheme (10.48550/arXiv.<id>); no snippet displayed it.

### 16. paszke2019pytorch
- **Citation:** Paszke A, Gross S, Massa F, Lerer A, Bradbury J, Chanan G, Killeen T, Lin Z, Gimelshein N, Antiga L, et al. PyTorch: an imperative style, high-performance deep learning library. In: *Advances in Neural Information Processing Systems 32 (NeurIPS 2019)*. Curran Associates, Inc.; 2019. pp. 8024–8035.
- **Main point:** The paper sets out the design principles and runtime of PyTorch, an imperative, Pythonic deep learning library that treats models as regular Python programs and still performs competitively on GPUs.
- **Verified with:** https://papers.nips.cc/paper_files/paper/2019/file/bdbca288fee7f92f2bfa9f7012727740-Paper.pdf (venue), https://github.com/1274085042/PyTorch-1.6.0Learn/blob/master/CITATION (a copy of PyTorch's official CITATION file with 21 authors, pages 8024–8035 and the publisher) and https://github.com/pytorch/pytorch/commit/005146711870a291f4a7a4cc82d97e1e586dcaff
- **Notes:** The NeurIPS website does not print page numbers, so the pages come from PyTorch's own citation file. There is no DOI.

### 17. wightman2019timm
- **Citation:** Wightman R. PyTorch Image Models. GitHub repository; 2019. https://github.com/huggingface/pytorch-image-models. doi:10.5281/zenodo.4414861
- **Main point:** An open-source PyTorch library of image-classification backbones, layers, training and evaluation scripts and pretrained weights, which is the source of the backbones compared in this manuscript.
- **Verified with:** https://github.com/rwightman/timm/blob/main/CITATION.cff (title "PyTorch Image Models", author Ross Wightman, year 2019, DOI 10.5281/zenodo.4414861, URL https://github.com/huggingface/pytorch-image-models)
- **Notes:** The DOI is the one the author declares in the repository's citation file. The Zenodo record itself could not be opened (HTTP 403).

### 18. cohen1968weighted
- **Citation:** Cohen J. Weighted kappa: nominal scale agreement with provision for scaled disagreement or partial credit. *Psychological Bulletin*. 1968;70(4):213–220. doi:10.1037/h0026256
- **Main point:** Weighted kappa extends Cohen's kappa by giving each disagreement a weight that reflects how serious it is. It is the basis for quadratic-weighted kappa on ordinal DR grades.
- **Verified with:** http://www.ncbi.nlm.nih.gov/pubmed/19673146 (1968 Oct;70(4):213–20) and an archive copy of the APA file named 10.1037/h0026256 that contains this article's text
- **Notes:** **The title differs from your draft.** The printed article and PubMed include the word "with": "…agreement **with** provision for…". The APA/Crossref record, and your draft, drop it. The printed title is used.

### 19. guo2017calibration
- **Citation:** Guo C, Pleiss G, Sun Y, Weinberger KQ. On calibration of modern neural networks. In: *Proceedings of the 34th International Conference on Machine Learning*. Proceedings of Machine Learning Research, vol. 70. PMLR; 2017. pp. 1321–1330.
- **Main point:** Modern deep networks are poorly calibrated, with depth, width, weight decay and Batch Normalization all affecting calibration. One-parameter temperature scaling is a simple and effective fix.
- **Verified with:** https://proceedings.mlr.press/v70/guo17a (an exact-phrase search for "PMLR 70:1321-1330" returns this page)
- **Notes:** There is no DOI.

### 20. field2007bootstrapping
- **Citation:** Field CA, Welsh AH. Bootstrapping clustered data. *Journal of the Royal Statistical Society: Series B (Statistical Methodology)*. 2007;69(3):369–390. doi:10.1111/j.1467-9868.2007.00593.x
- **Main point:** The paper analyses, mostly theoretically, the bootstrap schemes proposed for clustered data from one-way arrays. It shows that their variance-estimation properties depend on the assumed model and on whether clusters, units or both are resampled. It is the usual reference when resampling at the cluster level (for example, per patient).
- **Verified with:** https://academic.oup.com/jrsssb/article/69/3/369/7109361 (vol. 69, issue 3, June 2007, pp. 369–390, DOI)
- **Notes:** The journal name is given as it was at publication (Wiley-Blackwell). OUP now styles it "Journal of the Royal Statistical Society Series B: Statistical Methodology". The authors' full names come from a citation.

### 21. efron1993introduction
- **Citation:** Efron B, Tibshirani RJ. *An Introduction to the Bootstrap*. Monographs on Statistics and Applied Probability 57. New York: Chapman & Hall; 1993. ISBN 0-412-04231-2.
- **Main point:** A textbook introduction to the bootstrap and related resampling methods for standard errors, bias, prediction error and confidence intervals.
- **Verified with:** https://www.cambridge.org/core/journals/psychometrika/article/b-efron-and-r-j-tibshirani-1993-an-introduction-to-the-bootstrap-new-york-chapman-hall-xvi-436-pp-isbn-04120423t2-5000/D7CC806A82BF7AA651C2BBF745D58017 (a book review header: New York, Chapman & Hall, 1993, xvi + 436 pp.) and https://www.amazon.com/Introduction-Bootstrap-Monographs-Statistics-Probability/dp/0412042312 (series number 57)
- **Notes:** **DOI omitted.** A Springer DOI (10.1007/978-1-4899-4541-9) appears only on a citation-generator site, with an inconsistent year and publisher, and was not confirmed on a publisher page.

### 22. varoquaux2022machine
- **Citation:** Varoquaux G, Cheplygina V. Machine learning for medical imaging: methodological failures and recommendations for the future. *npj Digital Medicine*. 2022;5:48. doi:10.1038/s41746-022-00592-y
- **Main point:** The paper reviews how dataset choice, evaluation practice and publication incentives let biases into medical-imaging ML research and slow clinical progress, and it recommends remedies.
- **Verified with:** https://www.nature.com/articles/s41746-022-00592-y and https://pmc.ncbi.nlm.nih.gov/articles/PMC9005663/ (2022 Apr 12;5:48)
- **Notes:** 48 is an article number.

### 23. roberts2021common
- **Citation:** Roberts M, Driggs D, Thorpe M, Gilbey J, Yeung M, Ursprung S, Aviles-Rivero AI, Etmann C, McCague C, Beer L, et al. Common pitfalls and recommendations for using machine learning to detect and prognosticate for COVID-19 using chest radiographs and CT scans. *Nature Machine Intelligence*. 2021;3(3):199–217. doi:10.1038/s42256-021-00307-0
- **Main point:** A systematic review of ML models for COVID-19 diagnosis and prognosis from chest radiographs and CT. Methodological flaws and biases left none of the reviewed models ready for clinical use, and the review gives recommendations.
- **Verified with:** https://www.nature.com/articles/s42256-021-00307-0 (author metadata), https://discovery.dundee.ac.uk/en/publications/common-pitfalls-and-recommendations-for-using-machine-learning-to (author order) and https://fileserver-az.core.ac.uk/download/396376605.pdf (3(3), 199–217)

### 24. tejani2024claim
- **Citation:** Tejani AS, Klontzas ME, Gatti AA, Mongan JT, Moy L, Park SH, Kahn CE Jr; CLAIM 2024 Update Panel. Checklist for Artificial Intelligence in Medical Imaging (CLAIM): 2024 update. *Radiology: Artificial Intelligence*. 2024;6(4):e240300. doi:10.1148/ryai.240300
- **Main point:** The 2024 update of the CLAIM reporting checklist for AI studies in medical imaging, which reflects how fast the field has changed.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/38809149/ (authors and panel), https://pubs.rsna.org/doi/full/10.1148/ryai.240300 and https://pure.eur.nl/ws/files/165782184/tejani-et-al-2024-checklist-for-artificial-intelligence-in-medical-imaging-_claim_-2024-update.pdf (6(4), e240300)

### 25. collins2024tripod
- **Citation:** Collins GS, Moons KGM, Dhiman P, Riley RD, Beam AL, Van Calster B, Ghassemi M, Liu X, Reitsma JB, van Smeden M, et al. TRIPOD+AI statement: updated guidance for reporting clinical prediction models that use regression or machine learning methods. *BMJ*. 2024;385:e078378. doi:10.1136/bmj-2023-078378
- **Main point:** TRIPOD+AI is one 27-item reporting checklist for prediction-model studies, whether they use regression or machine learning. It replaces the TRIPOD 2015 checklist.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/38626948/ (all 34 authors, 2024 Apr 16;385:e078378) and https://www.bmj.com/content/385/bmj-2023-078378.full
- **Notes:** A correction notice exists (https://pmc.ncbi.nlm.nih.gov/articles/PMC11025451/). Check whether your journal wants it cited.

### 26. godau2025navigating
- **Citation:** Godau P, Kalinowski P, Christodoulou E, Reinke A, Tizabi M, Ferrer L, Jäger P, Maier-Hein L. Navigating prevalence shifts in image analysis algorithm deployment. *Medical Image Analysis*. 2025;102:103504. doi:10.1016/j.media.2025.103504
- **Main point:** Differences in class prevalence between development and deployment data distort a classifier's calibration, decision threshold and metric values. The paper gives a workflow that uses estimated deployment prevalence to adjust the model and its evaluation without new labels.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/40020420/ (2025 May;102:103504, DOI, 8 authors, e-published 19 Feb 2025)
- **Notes:** Volume 102, article number 103504 (May 2025). The MICCAI 2023 conference version is "Deployment of Image Analysis Algorithms Under Prevalence Shifts" (https://link.springer.com/chapter/10.1007/978-3-031-43898-1_38; arXiv:2303.12540).

### 27. voets2019reproduction
- **Citation:** Voets M, Møllersen K, Bongo LA. Reproduction study using public data of: Development and validation of a deep learning algorithm for detection of diabetic retinopathy in retinal fundus photographs. *PLOS ONE*. 2019;14(6):e0217541. doi:10.1371/journal.pone.0217541
- **Main point:** Re-implementing Gulshan et al. (JAMA 2016) on public data (Kaggle EyePACS and a public distribution of Messidor-2) did not reproduce the original AUC of 0.99.
- **Reproduced AUCs:** 0.951 (95% CI 0.947–0.956) on the Kaggle EyePACS test set and 0.853 (95% CI 0.835–0.871) on Messidor-2. The original study reported 0.99 on both test sets.
- **Verified with:** https://journals.plos.org/plosone/article?id=10.1371/journal.pone.0217541, https://pmc.ncbi.nlm.nih.gov/articles/PMC6553744/ (2019 Jun 6;14(6):e0217541) and https://pubmed.ncbi.nlm.nih.gov/31170223/
- **Notes:** The earlier arXiv versions (arXiv:1803.04337) reported different, lower AUCs (0.74 on EyePACS and 0.59 on Messidor-Original). Quote the PLOS ONE numbers.

### 28. lepetit2024maples
- **Citation:** Lepetit-Aimon G, Playout C, Boucher MC, Duval R, Brent MH, Cheriet F. MAPLES-DR: MESSIDOR Anatomical and Pathological Labels for Explainable Screening of Diabetic Retinopathy. *Scientific Data*. 2024;11(1):914. doi:10.1038/s41597-024-03739-6
- **Main point:** For 198 MESSIDOR images, the dataset provides new DR and macular-edema diagnoses and pixel-wise segmentation maps of 10 anatomical and pathological biomarkers.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/39179588/ (2024 Aug 23;11(1):914, DOI, 6 authors), https://www.nature.com/articles/s41597-024-03739-6 and https://arxiv.org/abs/2402.04258

### 29. wu2025portable
- **Citation:** Wu C, Restrepo D, Nakayama LF, Zago Ribeiro L, Shuai Z, Barboza NS, Sousa MLV, Fitterman RD, Pereira ADA, Regatieri CVS, et al. A portable retina fundus photos dataset for clinical, demographic, and diabetic retinopathy prediction. *Scientific Data*. 2025;12(1):323. doi:10.1038/s41597-025-04627-3
- **Main point:** mBRSET is the first public DR dataset taken with handheld retinal cameras in real-life, high-burden settings in Brazil. It holds 5,164 images from 1,291 patients, with clinical and demographic labels.
- **Verified with:** https://www.nature.com/articles/s41597-025-04627-3 (vol. 12, issue 1, article 323, published 22 Feb 2025, 13 authors) and https://pubmed.ncbi.nlm.nih.gov/39987104/
- **Notes:** The medRxiv preprint has a different title: "mBRSET: A Portable Retina Fundus Photos Benchmark Dataset for Clinical and Demographic Prediction".

---

## Item 30: Elsevier policy on generative AI in writing (no BibTeX entry)

**(c) Official page:** "Generative AI policies for journals", https://www.elsevier.com/about/policies-and-standards/generative-ai-policies-for-journals

- I could not open the page (HTTP 403).
- A university-proxy copy of the same path confirmed its title and opening text (www-elsevier-com.ucc.idm.oclc.org/about/policies-and-standards/generative-ai-policies-for-journals).
- Elsevier announced the updated policy at https://www.elsevier.com/connect/updated-generative-ai-policies-for-journals-supporting-responsible-use-while-protecting-trust

**(a) Required section heading. Uncertain: two wordings are in circulation.**

- **Current policy:** "Declaration of generative AI and AI-assisted technologies in the manuscript preparation process".
  - This wording comes from summaries of the updated policy by MIT's CEE Communication Lab (https://mitcommlab.mit.edu/cee/2026/11/01/using-generative-ai-for-your-scientific-writing-be-aware-of-journal-policies/) and CASRAI (https://casrai.org/guides/elsevier-generative-ai-authorship-policy). These are **secondary** sources; I could not read the heading on the official page.
  - Elsevier journal Guides for Authors also say authors must declare generative AI use "in the manuscript preparation process" on submission, which is consistent with this heading. Examples: https://www.elsevier.com/journals/journal-of-orthopaedic-science/0949-2658/guide-for-authors and https://www.elsevier.com/journals/journal-of-great-lakes-research/0380-1330/guide-for-authors.
- **Older wording,** still shown on Elsevier's own support site: "Declaration of generative AI and AI-assisted technologies in the writing process" (https://www.elsevier.support/publishing/answer/is-there-a-submission-checklist-i-can-use).
- **Placement:** at the end of the manuscript, immediately before the references. Basic grammar, spelling and punctuation checks need no declaration. Both points come from secondary summaries (CASRAI; Enago).

**(b) Template wording suggested by Elsevier (current version, from secondary sources):**

- First sentence, as shown by MIT CommLab: "During the preparation of this work, the author(s) used [NAME OF TOOL / SERVICE] in order to [REASON]." CASRAI prints it without the comma after "work".
- Second sentence, as shown by CASRAI: "After using this tool/service, the author(s) reviewed and edited the content as needed and take(s) full responsibility for the content of the published article."
- The older template on elsevier.support differs only in two places. It writes "[NAME TOOL / SERVICE]", and it ends "…for the content of the publication."

**Recommendation:** Before submission, open the official page and the target journal's Guide for Authors, and copy the heading and template from there.

# Part 1 reference verification notes

## How these were checked, and the limits

- `web_fetch` returned HTTP 403 for every URL tried (api.crossref.org, NCBI E-utilities, Europe PMC, pubmed.ncbi.nlm.nih.gov, and even example.com), and the shell has no network. No Crossref JSON record could be read directly.
- All metadata therefore comes from web-search snippets of authoritative pages: PubMed records (which expose `citation_authors`, `citation_volume`, `citation_issue`, `citation_doi`), publisher pages (aaojournal.org, thelancet.com, jamanetwork.com, nature.com, diabetesjournals.org, bjo.bmj.com, link.springer.com) and institutional repositories. The URL listed for each item is the page whose snippet showed the data.
- Status labels:
  - **VERIFIED**: every BibTeX field was seen on a PubMed or publisher record.
  - **VERIFIED, with caveat**: the reference is real and the metadata is correct, but one point is flagged below.
  - **NOT VERIFIED**: no entry in `part1.bib`.
- The findings paraphrase the abstracts, with numbers copied from them. A secondary source (news report, abstract mirror) is named whenever it was the only place a number was seen. Re-check those numbers against the abstract before submission.
- No citation key was changed. Two keys were added for item 23: `drasdo1974nonlinear` and `kolb2005facts`.

---

### 1. teo2021global — VERIFIED, with caveat
- **Citation:** Teo ZL, Tham YC, Yu M, Chee ML, Rim TH, Cheung N, Bikbov MM, Wang YX, Tang Y, Lu Y, et al. Global Prevalence of Diabetic Retinopathy and Projection of Burden through 2045: Systematic Review and Meta-analysis. *Ophthalmology*. 2021;128(11):1580–1591. doi:10.1016/j.ophtha.2021.04.027
- **Finding:** Among people with diabetes, global prevalence was 22.27% (95% CI 19.73–25.03%) for DR, 6.17% for vision-threatening DR (VTDR) and 4.07% for clinically significant macular oedema (CSME). The number of adults with DR is estimated at 103.12 million in 2020 and projected to reach 160.50 million by 2045 (VTDR 28.54 → 44.82 million; CSME 18.83 → 28.61 million).
- **Verified with:** https://www.aaojournal.org/article/S0161-6420(21)00321-3/pdf (citation meta: volume, issue, DOI, authors 1–7); https://pubmed.ncbi.nlm.nih.gov/33940045 (title, "2021 Nov;128(11):1580-1591"); numbers from the MEDLINE abstract mirror https://reference.medscape.com/medline/abstract/33940045
- **Caveat:** Authors 8–10 (Wang YX, Tang Y, Lu Y) were seen only on an OpenAlex-derived profile page (picoportal.org), which spells the 10th author "Yi Lü". The order is consistent with Google Scholar, but confirm on PubMed.

### 2. wilkinson2003proposed — VERIFIED
- **Citation:** Wilkinson CP, Ferris FL 3rd, Klein RE, Lee PP, Agardh CD, Davis M, Dills D, Kampik A, Pararajasegaram R, Verdaguer JT; Global Diabetic Retinopathy Project Group. Proposed international clinical diabetic retinopathy and diabetic macular edema disease severity scales. *Ophthalmology*. 2003;110(9):1677–1682. doi:10.1016/S0161-6420(03)00475-5
- **Finding:** The paper is a consensus classification with no outcome statistics. It proposes a five-stage DR scale: three low-risk stages (no apparent retinopathy, mild NPDR, moderate NPDR), then severe NPDR, then PDR. Diabetic macular oedema is classed as apparently present or apparently absent.
- **Verified with:** https://www.aaojournal.org/article/S0161-6420(03)00475-5/fulltext (citation meta: all 10 authors, volume 110, issue 9, pp. 1677–1682, DOI); https://pubmed.ncbi.nlm.nih.gov/13129861; abstract text from https://scholars.duke.edu/publication/709339
- **Note:** PubMed also lists the group author "Global Diabetic Retinopathy Project Group". The .bib lists only the 10 named authors.

### 3. etdrs1991grading — VERIFIED, with caveat
- **Citation:** Early Treatment Diabetic Retinopathy Study Research Group. Grading diabetic retinopathy from stereoscopic color fundus photographs—an extension of the modified Airlie House classification. ETDRS report number 10. *Ophthalmology*. 1991;98(5 Suppl):786–806. doi:10.1016/S0161-6420(13)38012-9
- **Finding:** The report extends the modified Airlie House classification for ETDRS grading: it adds steps to some scales, separates characteristics that were previously combined, and expands macular-oedema grading. Inter-grader agreement was substantial (weighted κ 0.61–0.80) for haemorrhages/microaneurysms, hard exudates, new vessels, fibrous proliferation and macular oedema. It was moderate (κ 0.41–0.60) for soft exudates, IRMA and venous beading.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/2062513/ (title, abstract, κ values); https://www.aaojournal.org/article/S0161-6420(13)38012-9/pdf (article record). Pages 786–806 come from the AAO guideline reference list (https://eguideline.guidelinecentral.com/i/557414-diabetic-retinopathy/3). The "98(5 Suppl)" issue format comes from the sibling PubMed records of ETDRS reports 12 and 13.
- **Caveat:** The DOI was not shown verbatim. It equals "10.1016/" plus the aaojournal PII, the same pattern shown on sibling aaojournal records, and an exact-DOI search returns this article.
- Do not confuse this with the 2020 *Ophthalmology* article "Assessing the Severity of Diabetic Retinopathy: ETDRS Report Number 10" (PII S0161-6420(19)32373-5).

### 4. cheung2010diabetic — VERIFIED, with caveat
- **Citation:** Cheung N, Mitchell P, Wong TY. Diabetic retinopathy. *Lancet*. 2010;376(9735):124–136. doi:10.1016/S0140-6736(09)62124-3
- **Finding:** This Seminar describes DR as the leading cause of preventable blindness in working-aged people. It is found in about one third of people with diabetes and is linked to higher risk of stroke, coronary heart disease and heart failure.
- **Verified with:** https://www.thelancet.com/pdfs/journals/lancet/PIIS0140-6736(09)62124-3.pdf (authors; "Seminar, Volume 376, Issue 9735, p124-136, July 10, 2010"); https://pubmed.ncbi.nlm.nih.gov/20580421/
- **Caveat:** The DOI was derived from the Lancet PII. The PII-to-DOI pattern was confirmed on a sibling Lancet record, and an exact-DOI search returns this article.

### 5. gulshan2016development — VERIFIED (metadata); the Messidor-2 numbers are partly secondary
- **Citation:** Gulshan V, Peng L, Coram M, Stumpe MC, Wu D, Narayanaswamy A, Venugopalan S, Widner K, Madams T, Cuadros J, et al. Development and Validation of a Deep Learning Algorithm for Detection of Diabetic Retinopathy in Retinal Fundus Photographs. *JAMA*. 2016;316(22):2402–2410. doi:10.1001/jama.2016.17216
- **Finding (referable DR):**
  - **EyePACS-1:** at the high-specificity operating point, sensitivity was 90.3% (95% CI 87.5–92.7%) and specificity 98.1% (97.8–98.5%). At the high-sensitivity point, sensitivity was 97.5% (95.8–98.7%) and specificity 93.4% (92.8–94.0%).
  - **Messidor-2:** at the high-specificity point, sensitivity was 87.0% and specificity 98.5% (1,748 images from 874 patients).
  - **AUC:** 0.991 on EyePACS-1 and 0.990 on Messidor-2.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/27898976/ (all metadata and the 15 authors); EyePACS-1 numbers from the JAMA figure legend at https://jamanetwork.com/journals/jama/fullarticle/2588763
- **Caveat:** The Messidor-2 sensitivity and specificity come only from a secondary report (https://www.aclsonline.us/articles/google-successfully-helps-to-identify-diabetic-blindness-with-ai/). The AUCs are as quoted by the peer-reviewed replication study (Voets et al., https://arxiv.org/pdf/1803.04337v1). **The Messidor-2 high-sensitivity operating point was not verified.** Check all of these against the JAMA abstract.

### 6. ting2017development — VERIFIED, with caveat
- **Citation:** Ting DSW, Cheung CY, Lim G, Tan GSW, Quang ND, Gan A, Hamzah H, Garcia-Franco R, San Yeo IY, Lee SY, et al. Development and Validation of a Deep Learning System for Diabetic Retinopathy and Related Eye Diseases Using Retinal Images From Multiethnic Populations With Diabetes. *JAMA*. 2017;318(22):2211–2223. doi:10.1001/jama.2017.18152
- **Finding:** The deep learning system detected referable DR with AUC 0.936, sensitivity 90.5% and specificity 91.6%. For vision-threatening DR it reached AUC 0.958, sensitivity 100% and specificity 91.1%. The source does not say which validation dataset these figures come from.
- **Verified with:** https://jamanetwork.com/journals/jama/fullarticle/2665775 (authors, PMID 29234807); https://www.medscape.com/medline/abstract/29234807 (full author list, 29 authors); pages from https://www.ovs.cuhk.edu.hk/wp-content/uploads/2019/02/io1718.pdf ("JAMA. 2017 Dec 12;318(22):2211-2223").
- **Caveat:** The numbers were seen only in news reports of the abstract (https://medicalxpress.com/news/2017-12-artificial-intelligence-ca-retinopathy.html). The DOI was not shown verbatim, but an exact-DOI search returns this article.

### 7. gargeya2017automated — VERIFIED
- **Citation:** Gargeya R, Leng T. Automated Identification of Diabetic Retinopathy Using Deep Learning. *Ophthalmology*. 2017;124(7):962–969. doi:10.1016/j.ophtha.2017.02.008
- **Finding:** The model was developed and tested on 75,137 public fundus images. It achieved AUC 0.97 with 94% sensitivity and 98% specificity in 5-fold cross-validation, and AUC 0.94 on MESSIDOR 2 and 0.95 on E-Ophtha.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/28359545/ ("2017 Jul;124(7):962-969"); DOI in the aaojournal supplement URL https://www.aaojournal.org/cms/10.1016/j.ophtha.2017.02.008/attachment/be768066-2b05-48cb-89a0-e18bbec8a779/mmc1.pdf; results from https://www.medscape.com/medline/abstract/28359545; image count from https://www.aao.org/eyenet/article/diabetic-retinopathy-and-deep-learning
- **Note:** The first author's given name was not seen, so the .bib uses the initial.

### 8. abramoff2016improved — VERIFIED (metadata); numbers from an abstract mirror
- **Citation:** Abràmoff MD, Lou Y, Erginay A, Clarida W, Amelon R, Folk JC, Niemeijer M. Improved Automated Detection of Diabetic Retinopathy on a Publicly Available Dataset Through Integration of Deep Learning. *Invest Ophthalmol Vis Sci*. 2016;57(13):5200–5206. doi:10.1167/iovs.16-19964
- **Finding:** On Messidor-2, the deep-learning-enhanced device (IDx-DR X2.1) detected referable DR with sensitivity 96.8% (95% CI 93.3–98.8%) and specificity 87.0% (84.2–89.4%). There were 6/874 false negatives, giving a negative predictive value of 99.0%.
- **Verified with:** https://iro.uiowa.edu/esploro/outputs/journalArticle/Improved-Automated-Detection-of-Diabetic-Retinopathy/9983806287502771 (citation meta: all fields); https://pubmed.ncbi.nlm.nih.gov/27701631/; numbers from the abstract copy at https://scispace.com/journals/investigative-ophthalmology-visual-science-387eekfr/2016
- **Caveat:** The AUC was not verified.

### 9. abramoff2018pivotal — VERIFIED
- **Citation:** Abràmoff MD, Lavin PT, Birch M, Shah N, Folk JC. Pivotal trial of an autonomous AI-based diagnostic system for detection of diabetic retinopathy in primary care offices. *NPJ Digit Med*. 2018;1:39. doi:10.1038/s41746-018-0040-6
- **Finding:** The trial enrolled 900 people with diabetes at primary care clinics. The reference standard was Wisconsin Reading Center grading of more-than-mild DR (ETDRS level ≥35 and/or DME). The AI system reached sensitivity 87.2% (95% CI 81.8–91.2%; target >85%), specificity 90.7% (88.3–92.7%; target >82.5%) and imageability 96.1%.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/31304320 ("2018 Aug 28:1:39", DOI, authors); https://www.nature.com/articles/s41746-018-0040-6 (journal, issue 1); sensitivity and specificity also in the authors' abstract http://webeye.ophth.uiowa.edu/abramoff/MDA-MacSocAbst-2018-02-22.pdf; imageability from https://www.medscape.com/viewarticle/901297; enrolment and the more-than-mild-DR definition from the abstract copy at https://www.academia.edu/124808692/Pivotal_trial_of_an_autonomous_AI_based_diagnostic_system_for_detection_of_diabetic_retinopathy_in_primary_care_offices
- **Note:** 39 is the article number, stored in `pages`.

### 10. ruamviboonsuk2019deep — VERIFIED, with caveat
- **Citation:** Ruamviboonsuk P, Krause J, Chotcomwongse P, Sayres R, Raman R, Widner K, Campana BJL, Phene S, Hemarat K, Tadarati M, et al. Deep learning versus human graders for classifying diabetic retinopathy severity in a nationwide screening program. *NPJ Digit Med*. 2019;2:25. doi:10.1038/s41746-019-0099-8
- **Finding:** The study validated a deep learning algorithm against Thai human graders on 25,326 gradable retinal images from Thailand's nationwide community screening programme, grading DR severity and referable DME.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/31304372/ (volume, article number, DOI, authors); https://research.google/pubs/deep-learning-versus-human-graders-for-classifying-diabetic-retinopathy-severity-in-a-nationwide-screening-program/ (image count); corrected author spelling at https://pubmed.ncbi.nlm.nih.gov/31341955/ and https://pmc.ncbi.nlm.nih.gov/articles/PMC6550283/
- **Caveats:**
  - The original PubMed record spells the first author "Raumviboonsuk". An Author Correction (npj Digit Med 2019;2:68, doi:10.1038/s41746-019-0146-5) fixed it to "Ruamviboonsuk", which the .bib uses.
  - **The sensitivity and specificity of the algorithm versus the graders were not verified.** A blog summary says the algorithm cut false negatives by 23% at a 2% cost in false positives; confirm this against the abstract.
  - The issue number was not seen, so it was omitted.

### 11. bellemo2019artificial — VERIFIED (metadata); AUC not verified
- **Citation:** Bellemo V, Lim ZW, Lim G, Nguyen QD, Xie Y, Yip MYT, Hamzah H, Ho J, Lee XQ, Hsu W, et al. Artificial intelligence using deep learning to screen for referable and vision-threatening diabetic retinopathy in Africa: a clinical validation study. *Lancet Digit Health*. 2019;1(1):e35–e44. doi:10.1016/S2589-7500(19)30004-4
- **Finding:** The AI model was validated prospectively in Zambia's population-based screening programme on 4,504 fundus images from 3,093 eyes of 1,574 people with diabetes. The outcomes were AUC, sensitivity and specificity for referable DR, plus sensitivity for vision-threatening DR and DMO, against retinal specialists.
- **Verified with:** https://www.thelancet.com/journals/landig/article/PIIS2589-7500(19)30004-4/fulltext (citation meta: volume, issue, DOI); https://pubmed.ncbi.nlm.nih.gov/33323239/ (authors); participant numbers from https://scholars.duke.edu/publication/1368900; pages e35–e44 from a citing reference list (https://www.magonlinelibrary.com/doi/abs/10.12968/bjhc.2019.0066), which matches the issue range e1–e44.
- **Caveat:** **The AUC, sensitivity and specificity values were not verified.**

### 12. lee2021multicenter — VERIFIED
- **Citation:** Lee AY, Yanagihara RT, Lee CS, Blazes M, Jung HC, Chee YE, Gencarella MD, Gee H, Maa AY, Cockerham GC, et al. Multicenter, Head-to-Head, Real-World Validation Study of Seven Automated Artificial Intelligence Diabetic Retinopathy Screening Systems. *Diabetes Care*. 2021;44(5):1168–1175. doi:10.2337/dc20-1877
- **Finding:** Seven AI algorithms were applied to 311,604 images from 23,724 US veterans. Negative predictive values were high (82.72–93.69%), but sensitivities varied widely (50.98–85.90%). Against the arbitrated reference, most algorithms performed no better than human graders. Two achieved higher sensitivity, and one had comparable sensitivity (80.47%) and specificity (81.28%).
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/33402366 (DOI, authors); pages from https://diabetesjournals.org/care/article-split/44/5/1168/138752/Multicenter-Head-to-Head-Real-World-Validation and the PMC PDF ("1168..1175"); results from https://www.medscape.com/medline/abstract/33402366
- **Note:** An erratum exists (PMID 33972325).

### 13. dai2021deep — VERIFIED (metadata); performance numbers not verified
- **Citation:** Dai L, Wu L, Li H, Cai C, Wu Q, Kong H, Liu R, Wang X, Hou X, Liu Y, et al. A deep learning system for detecting diabetic retinopathy across the disease spectrum. *Nat Commun*. 2021;12(1):3242. doi:10.1038/s41467-021-23458-5
- **Finding:** DeepDR performs real-time image-quality assessment, lesion detection and grading from early to late DR. It was trained on 466,247 fundus images from 121,342 patients and evaluated on 200,136 images from 52,004 patients plus three external datasets with 209,322 images.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/34050158/ (all metadata); dataset sizes from the abstract copy at https://scispace.com/pdf/a-deep-learning-system-for-detecting-diabetic-retinopathy-5f5riol65d.pdf
- **Caveat:** The AUCs were not verified.

### 14. dai2024deep — VERIFIED (metadata); results only partly verified
- **Citation:** Dai L, Sheng B, Chen T, Wu Q, Liu R, Cai C, Wu L, Yang D, Hamzah H, Liu Y, et al. A deep learning system for predicting time to progression of diabetic retinopathy. *Nat Med*. 2024;30(2):584–594. doi:10.1038/s41591-023-02702-z
- **Finding:** DeepDR Plus predicts the time to DR progression within 5 years from fundus images alone. It was pretrained on 717,308 fundus images from 179,327 participants with diabetes and validated on a multiethnic, multi-country dataset.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/38177850/ (all metadata, Epub 4 Jan 2024); https://www.nature.com/articles/s41591-023-02702-z; the pretraining numbers appear verbatim from the abstract only on https://muckrack.com/zhouyu-guan (secondary).
- **Caveat:** The concordance index and screening-interval results were not verified.

### 15. krause2018grader — VERIFIED; the Messidor-2 detail is NOT verified
- **Citation:** Krause J, Gulshan V, Rahimy E, Karth P, Widner K, Corrado GS, Peng L, Webster DR. Grader Variability and the Importance of Reference Standards for Evaluating Machine Learning Models for Diabetic Retinopathy. *Ophthalmology*. 2018;125(8):1264–1272. doi:10.1016/j.ophtha.2018.01.034
- **Finding:** Retinal-specialist adjudication served as the reference standard. Against it, κ was 0.82–0.91 for individual retinal specialists, 0.80–0.84 for ophthalmologists and 0.84 for the algorithm. For moderate-or-worse DR, the ophthalmologists' majority decision had sensitivity 0.838 and specificity 0.981, while the algorithm had sensitivity 0.971, specificity 0.923 and AUC 0.986. Missed microaneurysms were the most common adjudication discrepancy (36%). Tuning the algorithm on a small set of adjudicated grades raised its AUC for moderate-or-worse DR from 0.934 to 0.986.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/29548646/ ("2018 Aug;125(8):1264-1272"); https://www.aaojournal.org/cms/10.1016/j.ophtha.2018.01.034/attachment/68894cd0-51c9-40df-99b6-14cb52400058/mmc1.pdf (8 authors, DOI, 36% figure); https://www.medscape.com/medline/abstract/29548646 (κ, sensitivity, specificity, AUC); 0.934 → 0.986 from https://www.reviewofoptometry.com/breakingnews/article/clinical-acumen-boosts-ai-accuracy
- **UNCERTAIN:** I could not confirm that this paper adjudicated Messidor-2 or released adjudicated Messidor-2 grades. The abstract does not mention Messidor-2, and the full text (aaojournal or arXiv 1710.01711) was not accessible. Check the Methods before citing this paper for "Messidor-2 adjudicated grades".

### 16. sayres2019using — VERIFIED
- **Citation:** Sayres R, Taly A, Rahimy E, Blumer K, Coz D, Hammel N, Krause J, Narayanaswamy A, Rastegar Z, Wu D, et al. Using a Deep Learning Algorithm and Integrated Gradients Explanation to Assist Grading for Diabetic Retinopathy. *Ophthalmology*. 2019;126(4):552–564. doi:10.1016/j.ophtha.2018.11.016
- **Finding:** Readers graded 1,796 fundus images from 1,612 patients in three conditions: unassisted, with model-predicted grades, and with grades plus integrated-gradients heatmaps. Grades-only assistance improved accuracy (P < 0.001). Adding heatmaps improved accuracy for patients with DR (P < 0.001) but reduced it for patients without DR (P = 0.006).
- **Verified with:** https://www.aaojournal.org/article/S0161-6420(18)31575-6/fulltext (citation meta: volume, issue, DOI); pages from https://stanfordhealthcare.org/publications/859/859499.html and the PubMed-format listing in https://www.hopkinsmedicine.org/-/media/wilmer/documents/ai/ai-related-publications-list.pdf; results from https://research.bidmc.org/eye/publications/using-deep-learning-algorithm-and-integrated-gradients-explanation-assist-grading
- **Note:** A news report gives sensitivity for moderate-or-worse DR of 79% unassisted versus 88–89% assisted; this is unverified secondary data.

### 17. liu2019comparison — VERIFIED
- **Citation:** Liu X, Faes L, Kale AU, Wagner SK, Fu DJ, Bruynseels A, Mahendiran T, Moraes G, Shamdas M, Kern C, et al. A comparison of deep learning performance against health-care professionals in detecting diseases from medical imaging: a systematic review and meta-analysis. *Lancet Digit Health*. 2019;1(6):e271–e297. doi:10.1016/S2589-7500(19)30123-2
- **Finding:** The search found 31,587 studies, of which 82 (147 patient cohorts) were included. Across the 69 studies with contingency tables, deep-learning sensitivity ranged from 9.7% to 100% (mean 79.1%) and specificity from 38.9% to 100% (mean 88.3%).
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/33323251 (all metadata); results from the version of record at https://discovery.ucl.ac.uk/10083316/8/Keane_A%20comparison%20of%20deep%20learning%20performance%20against%20health-care%20professionals%20in%20detecting%20diseases%20from%20medical%20imaging_VoR.pdf
- **Note:** A correction was published (Lancet Digit Health PII S2589-7500(19)30160-8). The pooled DL-versus-clinician estimates were not verified.

### 18. tufail2017automated — VERIFIED
- **Citation:** Tufail A, Rudisill C, Egan C, Kapetanakis VV, Salas-Vega S, Owen CG, Lee A, Louw V, Anderson J, Liew G, et al. Automated Diabetic Retinopathy Image Assessment Software: Diagnostic Accuracy and Cost-Effectiveness Compared with Human Graders. *Ophthalmology*. 2017;124(3):343–351. doi:10.1016/j.ophtha.2016.11.014
- **Finding:** Commercial (CE-marked) automated DR image assessment software was compared with human graders. EyeArt's sensitivity was 94.7% (95% CI 94.2–95.2%) for any retinopathy, 93.8% (92.9–94.6%) for referable retinopathy and 99.6% (97.0–99.9%) for proliferative retinopathy.
- **Verified with:** https://www.aaojournal.org/article/S0161-6420(16)32018-8/fulltext (citation meta: all fields); https://pubmed.ncbi.nlm.nih.gov/28024825/ (authors); results from https://www.medscape.com/medline/abstract/28024825
- **Caveat:** The Retmarker and iGradingM figures and the cohort size were not verified.

### 19. abramoff2013automated — VERIFIED (metadata); Messidor-2 size from dataset pages
- **Citation:** Abràmoff MD, Folk JC, Han DP, Walker JD, Williams DF, Russell SR, Massin P, Cochener B, Gain P, Tang L, et al. Automated analysis of retinal images for detection of referable diabetic retinopathy. *JAMA Ophthalmol*. 2013;131(3):351–357. doi:10.1001/jamaophthalmol.2013.1743
- **Finding:** The paper evaluated the Iowa Detection Program for referable DR on the Messidor-2 dataset. **Messidor-2 contains 874 examinations (1,748 images, two macula-centred images per exam).** These are 529 exams (1,058 images) from the original Messidor plus 345 exams (690 images) from Brest University Hospital.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/23494039/ (all metadata, 14 authors); the 529-exam/1,058-image figure from the distributor ADCIS (https://www.adcis.net/fr/logiciels-tiers/messidor2-fr/); the 345/690 and 874/1,748 totals from a summary of that page (https://github.com/openmedlab/Awesome-Medical-Dataset/blob/main/resources/Messidor-2.md). The totals are consistent with "1,748 images from 874 patients" quoted for Gulshan 2016 (item 5).
- **UNCERTAIN:**
  - The paper's own abstract could not be retrieved.
  - Its sensitivity, specificity and AUC were not verified.
  - The claim that this paper *introduced* Messidor-2 was not confirmed.

### 20. decenciere2014feedback — VERIFIED, with caveat
- **Citation:** Decencière E, Zhang X, Cazuguel G, Laÿ B, Cochener B, Trone C, Gain P, Ordóñez-Varela JR, Massin P, Erginay A, et al. Feedback on a publicly distributed image database: the Messidor database. *Image Anal Stereol*. 2014;33(3):231–234. doi:10.5566/ias.1155
- **Finding:** This short communication reviews the Messidor database of fundus images, distributed publicly since 2008 to evaluate automatic lesion segmentation and DR grading. It analyses user feedback after more than six years of distribution. The abstract gives no image count.
- **Verified with:** https://people.cmm.minesparis.psl.eu/files/databases/ ("v. 33, n. 3, p. 231-234, aug. 2014"); author list from the article PDF https://pdfs.semanticscholar.org/0c39/a9eb147b49f3b1775b231bb16de119424994.pdf (12 authors); https://ias-iss.org/ojs/IAS/article/download/1155/959/2541
- **Caveats:**
  - The DOI was confirmed only by the URL https://doi.org/10.5566/ias.1155 appearing in search results, which matches the journal's article ID 1155.
  - The PDF spells "Laÿ"; HAL spells "Lay".

### 21. cuadros2009eyepacs — VERIFIED
- **Citation:** Cuadros J, Bresnick G. EyePACS: an adaptable telemedicine system for diabetic retinopathy screening. *J Diabetes Sci Technol*. 2009;3(3):509–516. doi:10.1177/193229680900300315
- **Finding:** EyePACS is a licence-free, web-based DR screening system for image capture, transmission and review. Its California pilot (2005–2006) recorded 3,562 encounters, and by publication it had expanded to over 120 primary care sites with over 34,000 screenings.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/20144289/ (all metadata); results from https://www.medscape.com/medline/abstract/20144289

### 22. Microaneurysm size (diameter range; 125 µm cut-off) — NOT VERIFIED
- I could not find an accessible peer-reviewed page whose text I could read and quote for either claim, so there is no key, no quote and no .bib entry.
- **Leads to check by hand (unverified):**
  - **ETDRS report 10 (`etdrs1991grading`):** full text at https://www.aaojournal.org/article/S0161-6420(13)38012-9/pdf, not readable from this environment.
  - **Walter T et al., "Automatic detection of microaneurysms in color fundus images", *Med Image Anal* 2007 (PMID 17950655).** The phrasing "usually 10–100 µm, always below 125 µm" appears in a French ophthalmology textbook chapter (clemedicine.com) and in a low-quality conference paper (waset.org); neither is citable. I did not confirm that Walter et al. contains it.
  - **Klein R et al., "Retinal microaneurysm counts and 10-year progression of diabetic retinopathy", *Arch Ophthalmol* 1995 (PMID 7487599):** may give the photographic grading definition.
- The repository's research plan states "A microaneurysm is under 125 µm across". That statement still needs a source.

### 23. bennett1994improvements — VERIFIED; plus a source for µm per degree
- **Citation:** Bennett AG, Rudnicka AR, Edgar DF. Improvements on Littmann's method of determining the size of retinal features by fundus photography. *Graefes Arch Clin Exp Ophthalmol*. 1994;232(6):361–367. doi:10.1007/BF00175988
- **Finding:** Littmann's formula converts image size on a telecentric fundus camera to true retinal size using corneal radius, ametropia and an ocular factor q. The paper offers three new ways to obtain q: reducing axial length by a constant 1.82 mm, building a personalised schematic eye, and ray tracing through that eye for peripheral retina.
- **Verified with:** https://pubmed.ncbi.nlm.nih.gov/8082844/ (all metadata); https://link.springer.com/article/10.1007/BF00175988 (pp. 361–367); method summary from https://scispace.com/journals/graefes-archive-for-clinical-and-experimental-ophthalmology-unyt4nur (secondary).
- **Retinal distance per degree:** "One degree of visual angle is equal to 288 μm on the retina without correction for shrinkage". That is **0.288 mm/deg**.
  - Source: Kolb H, Facts and Figures Concerning the Human Retina, Webvision (NCBI Bookshelf), https://www.ncbi.nlm.nih.gov/books/NBK11556/ (key `kolb2005facts`).
  - The Webvision version at https://www.webvision.pitt.edu/book/part-xiii-facts-and-figures-concerning-the-human-retina/ attributes the value to Drasdo & Fowler 1974.
  - Primary paper: Drasdo N, Fowler CW. Non-linear projection of the retinal image in a wide-angle schematic eye. *Br J Ophthalmol*. 1974;58(8):709–714. doi:10.1136/bjo.58.8.709 (key `drasdo1974nonlinear`; metadata verified at https://bjo.bmj.com/content/58/8/709.share).
- **Caveats:**
  - I did not read the 288 µm figure in Drasdo & Fowler's own text; it is the Webvision attribution.
  - The projection is non-linear: mm per degree falls with eccentricity (BioNumbers 105343). Multiplying 45° × 0.288 mm gives about 13 mm, which is a linear approximation, not a sourced value. No source was found for the retinal diameter covered by a 45° photograph.

---

## Venue note (for the request to use Q1/top journals in the literature review)
- Items 1–19 appear in leading clinical or digital-health journals: *Ophthalmology*, *JAMA*, *The Lancet*, *JAMA Ophthalmology*, *IOVS*, *Diabetes Care*, *Nature Medicine*, *Nature Communications*, *npj Digital Medicine* and *The Lancet Digital Health*.
- Items 20 (*Image Analysis & Stereology*), 21 (*J Diabetes Sci Technol*), 23 (*Graefe's Archive*, *Br J Ophthalmol*) and the Webvision chapter are smaller or older venues. They are kept because they are the primary sources for a dataset, a system or a measurement method.
- I did not check SJR/JCR quartiles. Confirm on SCImago or JCR before the manuscript describes any of these as "Q1".

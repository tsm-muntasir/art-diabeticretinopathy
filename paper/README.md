# Manuscript draft

Target journal: *Computers in Biology and Medicine* (Elsevier). The draft uses Elsevier's `elsarticle` class with
numbered references, line numbers and 12 pt preprint layout.

**Status: draft, not ready to submit.** Introduction, related work, methods, the trainability results and most of
the discussion are written. Every result from the real-data experiments (Stages 0–2) is missing, because those
experiments have not been run yet. Missing items are printed in **red** in the PDF:

| Marker | Meaning |
|---|---|
| `\tbd{...}` | Text or details that depend on experiments, or author details |
| `\ph` | One missing number in a table |
| `\citeneeded{...}` | A statement that still needs a verified citation |

Never replace a red marker with a number that did not come from your own experiment outputs.

## Files

| File | Content |
|---|---|
| `main.tex` | Title, abstract, keywords, declarations, bibliography |
| `sections/*.tex` | Introduction, related work, methods, results, discussion, conclusion, appendix |
| `figures/lgzoom.tex` | LG-Zoom architecture diagram (TikZ, no image file needed) |
| `references.bib` | 80 references checked against PubMed, publisher and proceedings records |
| `reference_notes/` | How each reference was checked, its main finding, and open points |
| `highlights.txt` | Highlights for the submission system (3–5 bullets, ≤ 85 characters) |
| `manuscript_draft.pdf` | Snapshot of the compiled draft |

## Build the PDF

- **Overleaf:** upload the `paper/` folder (or a zip of it), set `main.tex` as the main document and pdfLaTeX as
  the compiler.
- **Local:** `cd paper && latexmk -pdf main.tex`.
- **GitHub:** the `paper` workflow compiles the PDF on every change under `paper/`. Download it from
  Actions → paper → latest run → artifact `manuscript-pdf`.

## Filling in the results

| Placeholder | Where the numbers come from |
|---|---|
| Table 2 counts, upsampling fractions | Output of notebook `01_prepare_data` (manifest counts and the native-resolution report) |
| Table 6 (Stage 0) | Notebook `02_train` with `STAGE = "stage0"`: validation metrics in each run's `history.csv`, parameters and GMACs in `config.json` |
| Table 7 (resolution), primary endpoint | `STAGE = "stage1"`: `runs/summary_all.csv`, confidence intervals in `eval/metrics_*.json`; primary endpoint with `python -m drhr.compare --a .../pred_messidor2_768.csv --b .../pred_messidor2_256.csv` |
| Tables 8 and 9 (LG-Zoom, ablations) | `STAGE = "stage2"` and `"stage2_ablation"`, compared with `drhr.compare` on the same images |
| Fig. 2 | Plot `mild_vs_none_auc` and its CI against input size from the Stage 1 `metrics_*.json` files |
| Abstract, Sections 1, 5, 6 | Rewrite the red sentences from the final numbers; the LaTeX comments in `discussion.tex` and `conclusion.tex` list what to cover |

## Check before submission

1. **Microaneurysm size (Introduction):** find and read a source for the diameter statement, for example the ETDRS
   grading definition, then replace `\citeneeded`.
2. **Messidor-2 adjudicated grades:** confirm in the Methods of Krause et al. (2018) that the released grades come
   from that study.
3. **Reference details:** the reference check could not open Crossref, so fields were confirmed from search
   records. Run every DOI through https://doi.org and fix anything that differs. The `reference_notes/` files list
   the entries with weaker confirmation (for example ConvNeXt, RepViT and InceptionNeXt pages and DOIs; authors 8–10
   of Teo et al.; derived DOIs of Ting et al., ETDRS report 10 and Cheung et al.).
4. **Dataset counts:** 35,126 EyePACS and 3,662 APTOS images come from secondary sources; confirm them from your
   downloaded files.
5. **Journal rank:** confirm the Q1 status of the target journal in the list your university uses (Scimago or JCR)
   and in which subject category.
6. **Reporting checklists:** fill in CLAIM 2024 and TRIPOD+AI and add them as supplementary files.
7. **Authors and declarations:** replace author names, affiliations, CRediT roles, funding and competing
   interests.

## Use of AI assistance

Parts of this draft, the reference search and the code were produced with an AI assistant. Elsevier requires
authors to declare this in a section before the references, and the draft already contains that section. Fill in
the tool name and keep the declaration; copy the exact heading and wording from the journal's Guide for Authors.
The authors are responsible for every statement, number and reference in the paper. Read the whole text and
rewrite it in your own words wherever it does not say exactly what you mean.

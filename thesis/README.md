# Thesis (LaTeX, for Overleaf)

- `main.tex`: front page, lists, chapters, bibliography, AI statement appendix.
- `chapters/`: one file per chapter. Each starts with comments saying what goes there and
  where the material is in this repo (experiment log entries, docs, figures).
- `figures/`: PDF copies of the thesis figures (regenerate with `src/make_thesis_figures.py` and
  `src/make_decider_figures.py`, then copy here). Captions: `../figures/figures.tex`.
- `references.bib`: entries marked TODO verify must be checked before submission.
- Red `[TODO: ...]` marks show unfinished parts in the PDF.

Overleaf: New Project, Upload Project, choose `thesis.zip` (made from this folder). Compiler:
pdfLaTeX, bibliography: BibTeX (Overleaf defaults).

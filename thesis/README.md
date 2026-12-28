# Thesis (LaTeX)

- `main.tex`: title page, lists, chapters, bibliography and appendices.
- `chapters/`: one file per chapter.
- `figures/`: the figures used in the thesis. The scripts are in `../src/` (`make_*.py`).
- `references.bib`: the bibliography.

Build the PDF from the root of the repository with `python tools/pdf/make_pdf.py`, or compile `main.tex`
with pdfLaTeX and BibTeX.

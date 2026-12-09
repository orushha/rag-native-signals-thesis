#!/bin/bash
# Experiment report (Chapters 4 to 6 with an overview) as Word, numbered as in the full thesis.
# Needs a compiled thesis (main.aux, main.bbl). Run from the repo root:
#   bash tools/word/build_report.sh  ->  thesis/experiment_report.docx
set -euo pipefail
W=$(mktemp -d)
mkdir -p "$W/fig"
for f in thesis/figures/*.pdf; do pdftoppm -png -r 200 -singlefile "$f" "$W/fig/$(basename "$f" .pdf)" 2>/dev/null; done
MAIN=thesis/report_experiments.tex CHAP0=3 BIB_SUBSET=1 NO_TODO=1 python3 tools/word/prep.py thesis "$W/report.tex"
pandoc "$W/report.tex" -f latex -t docx -o "$W/raw.docx" --resource-path="$W"
TITLE_END=Overview TOC_BEFORE="4 Data and experimental setup" BIG="When Is Reranking Worth It" \
  python3 tools/word/post.py "$W/raw.docx" thesis/experiment_report.docx
rm -rf "$W"

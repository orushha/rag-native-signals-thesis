#!/bin/bash
# Word version of the thesis, for reading and editing (Overleaf stays the master).
# Needs a compiled thesis (main.aux, main.bbl), pandoc and pdftoppm. Run from the repo root:
#   bash tools/word/build.sh  ->  thesis/thesis_draft.docx
set -euo pipefail
W=$(mktemp -d)
mkdir -p "$W/fig"
for f in thesis/figures/*.pdf; do pdftoppm -png -r 200 -singlefile "$f" "$W/fig/$(basename "$f" .pdf)" 2>/dev/null; done
python3 tools/word/prep.py thesis "$W/thesis_word.tex"
pandoc "$W/thesis_word.tex" -f latex -t docx -o "$W/raw.docx" --resource-path="$W"
python3 tools/word/post.py "$W/raw.docx" thesis/thesis_draft.docx
rm -rf "$W"

#!/bin/bash
# Download BEIR SciFact (corpus 5,183 abstracts, 300 test claims). Run on the LOGIN node:
#   bash slurm/get_scifact.sh
set -euo pipefail
cd ~/rag-native-signals-thesis
mkdir -p data/beir && cd data/beir
if wget -q https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets/scifact.zip; then
  unzip -oq scifact.zip && rm scifact.zip
else
  echo "UKP mirror failed; trying Hugging Face"
  mkdir -p scifact/qrels
  wget -q -O scifact/corpus.jsonl.gz https://huggingface.co/datasets/BeIR/scifact/resolve/main/corpus.jsonl.gz
  wget -q -O scifact/queries.jsonl.gz https://huggingface.co/datasets/BeIR/scifact/resolve/main/queries.jsonl.gz
  wget -q -O scifact/qrels/test.tsv https://huggingface.co/datasets/BeIR/scifact-qrels/resolve/main/test.tsv
  gunzip -f scifact/corpus.jsonl.gz scifact/queries.jsonl.gz
fi
wc -l scifact/corpus.jsonl scifact/queries.jsonl scifact/qrels/test.tsv
md5sum scifact/corpus.jsonl scifact/qrels/test.tsv

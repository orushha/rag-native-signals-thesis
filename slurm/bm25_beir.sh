#!/bin/bash
#SBATCH --job-name=bm25_beir
#SBATCH --output=logs/%x_%j.out
#SBATCH --partition=cores
#SBATCH --cpus-per-task=4
#SBATCH --mem=16G
#SBATCH --time=03:00:00
# Adaptive Re-Ranking replication, step 1 (CPU): BEIR data (official UKP server) + BM25 top 50.
set -euo pipefail
cd ~/rag-native-signals-thesis
mkdir -p logs /home/orth/tmp
export TMPDIR=/home/orth/tmp TMP_DIR=/home/orth/tmp TMP=/home/orth/tmp TEMP=/home/orth/tmp
PY=env310/bin/python
$PY -c "import bm25s, Stemmer" 2>/dev/null || $PY -m pip install -q bm25s PyStemmer
URL=https://public.ukp.informatik.tu-darmstadt.de/thakur/BEIR/datasets

D_LIST=${DSETS:-scifact:nfcorpus:fiqa}
for DS in ${D_LIST//:/ }; do   # lists use ':' (e.g. DSETS=msmarco, SPLITS=train:dev)
  D=data/beir/$DS
  if [ ! -f $D/corpus.jsonl ]; then   # download inside the job; stop with a clear message if anything fails
    T=data/beir/tmp_$DS; rm -rf $T $D; mkdir -p $T
    wget -nv --tries=5 --waitretry=60 --timeout=120 -O $T.zip $URL/$DS.zip || { echo "ERROR: download of $DS failed"; exit 1; }
    unzip -oq $T.zip -d $T && rm $T.zip && mv $T/* $D && rmdir $T   # whatever the folder in the zip is called
    [ -f $D/corpus.jsonl ] || { echo "ERROR: $D/corpus.jsonl missing after unzip"; ls -R $D | head; exit 1; }
  fi
  ls $D $D/qrels
  S_LIST=${SPLITS:-train:test}
  for S in ${S_LIST//:/ }; do   # MS MARCO: SPLITS=train:dev (BEIR's "test" is the 43 TREC DL 2019 queries)
    M=0; [ $S = train ] && M=${MAXQ:-0}   # MAXQ: random sample of training queries (MS MARCO has 502k)
    X=""; case $DS in arguana|quora) X=--drop-self;; esac   # queries come from the corpus: drop the query itself
    $PY src/bm25_beir.py --beir-dir $D --split $S --k 50 --max-queries $M $X --out data/beir/${DS}_bm25_top50_$S.jsonl \
      --grades-out results/ar_${DS}_bm25_k50_${S}_grades.jsonl
  done
done

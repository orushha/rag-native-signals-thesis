# GPU jobs

SLURM scripts for the runs that need a GPU, on the HPC cluster of the IT University of Copenhagen.

| Scripts | What they do |
|---|---|
| `rerank_*.sh` | Score passages with the rerankers |
| `rq3_generate*.sh` | Generate answers with Qwen2.5 |
| `router_*.sh`, `m50k_*.sh` | Train and test the Adaptive Re-Ranking router |
| `latency_bench.sh`, `gen_latency.sh`, `e30_timing.sh` | Measure the time of every model |

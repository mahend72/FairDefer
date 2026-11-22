"""Read-only recomputation of solver status / runtime / gap evidence from sealed batches.csv.
Output: results/rebuttal_2026/f0_ablation/reviewer_response/solver_batches_recomputed.csv (one row per solve)."""
import sys
from pathlib import Path
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
SEALED = ROOT / "results/baf_corrected/raw"
OUT = ROOT / "results/rebuttal_2026/f0_ablation/reviewer_response/solver_batches_recomputed.csv"
COLS = ["experiment", "method", "alert_rate", "lambda", "trial", "batch", "batch_size", "experts", "solver_status",
        "solver_runtime", "total_runtime", "optimality_gap", "n"]
frames = []
for exp in ("main", "ablation", "groups", "capacities", "scalability"):
    folders = sorted((SEALED / exp).glob("*/batches.csv"))
    print(exp, len(folders), flush=True)
    for p in folders:
        d = pd.read_csv(p)
        d = d[d.solver_status != "NOT_APPLICABLE"]
        if len(d):
            frames.append(d[[c for c in COLS if c in d]])
pd.concat(frames, ignore_index=True).to_csv(OUT, index=False)
print("done", sum(len(f) for f in frames))

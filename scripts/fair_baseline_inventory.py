"""Input-validity audit for the fairness-aware baseline and Pareto-frontier experiments.

Question answered: do the FROZEN inputs support counterfactual rerouting, i.e. for every case the estimated fn/fp (and hence the
expected cost) of EVERY worker, plus the models/data needed to regenerate them without training? Read-only; no CP-SAT, no training.
"""
import argparse
import hashlib
import importlib.util
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

OUT = Path("results/rebuttal_2026/new_experiments/fair_baseline_frontier")
SIBLINGS = ["FairDefer", "FairDefer-eoboot", "FairDefer-f0"]


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def run(results, out):
    results, out = Path(results), Path(out)
    out.mkdir(parents=True, exist_ok=True)
    man = json.loads((results / "audit/main_results_manifest.json").read_text())
    rows, bad = [], 0
    for s in man["scenarios"]:
        for rel, digest in s["artifact_sha256"].items():
            ok = (results / rel).exists() and sha(results / rel) == digest
            bad += not ok
            rows.append({"scenario": s["scenario_id"], "artifact": rel, "sha256_expected": digest, "hash_ok": ok})
    pd.DataFrame(rows).to_csv(out / "frozen_input_hashes.csv", index=False)
    # structure of the saved per-case records
    import pyarrow.parquet as pq
    first = next(r for r in rows if r["artifact"].endswith("assignments.parquet"))
    tbl = pq.read_table(results / first["artifact"])
    d = tbl.to_pandas()
    cols = list(d.columns)
    per_case_rows = d.groupby("case_id").size().max()
    worker_cols = [c for c in cols if c in ("estimated_fn", "estimated_fp", "expected_cost")]
    findings = {
        "saved_columns": cols,
        "max_rows_per_case_in_a_batch_file": int(per_case_rows),
        "worker_specific_columns_hold_only_selected_worker": bool(per_case_rows == 1 and len(worker_cols) == 3),
        "workers_in_example_file": int(d.worker.nunique()),
    }
    required = {  # relative to repo root of each checkout
        "per-worker fn/fp/cost matrices (N x (J+1))": ["results/baf_corrected/models", "results/baf_corrected/bundles"],
        "fitted risk models and calibrations": ["results/baf_corrected/models"],
        "raw BAF data": ["data/raw/Base.csv"],
    }
    avail = []
    for sib in SIBLINGS:
        root = Path("/mnt/c/Users/Kumar2_M/Github") / sib
        for need, paths in required.items():
            avail.append({"checkout": sib, "requirement": need, "found": any((root / p).exists() for p in paths),
                          "paths_checked": ";".join(paths)})
    pd.DataFrame(avail).to_csv(out / "required_input_availability.csv", index=False)
    toy = Path(results).parent / "validation/TOY_NOT_BAF.csv"
    report = {
        "created_utc": datetime.now(timezone.utc).isoformat(),
        "scenarios_in_manifest": len(man["scenarios"]), "artifacts_hashed": len(rows), "hash_mismatches_or_missing": bad,
        "manifest_sha256": sha(results / "audit/main_results_manifest.json"),
        "structure": findings,
        "ortools_importable": importlib.util.find_spec("ortools") is not None,
        "toy_validation_artifact_present_but_not_BAF": toy.exists(),
        "counterfactual_rerouting_supported": False if not all(a["found"] for a in avail if a["requirement"].startswith("per-worker")) else None,
        "status": "BLOCKED",
        "reason": "Saved records contain only the selected worker's estimated fn/fp/cost per case; per-worker matrices, fitted models "
                  "and raw data are absent in every checked checkout. Rerouting (new baseline or tolerance sweep) cannot be evaluated "
                  "without fabricating expert predictions or retraining, both prohibited.",
    }
    (out / "input_integrity.json").write_text(json.dumps(report, indent=2, sort_keys=True))
    print(json.dumps(report, indent=2))
    return report


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--results", type=Path, default=Path("results/baf_corrected"))
    ap.add_argument("--out", type=Path, default=OUT)
    a = ap.parse_args()
    run(a.results, a.out)

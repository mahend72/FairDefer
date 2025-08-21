"""Replay realised costs and operational constraints from saved assignments."""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from fairdefer.utils import json_write


def verify(out, compare=None):
    counts = {"complete_scenarios":0, "failed_scenarios":0, "batches":0, "assignment_rows":0,
              "paired_main_assignments_identical":0}
    for path in sorted(out.glob("raw/*/*/trial.csv")):
        row = pd.read_csv(path).iloc[0]
        folder = path.parent
        batches = pd.read_csv(folder / "batches.csv")
        logs = json.loads((folder / "solver.json").read_text())
        if not row.complete:
            counts["failed_scenarios"] += 1
            assert batches.feasible.mean() < 1
            assert np.isnan(row.cost_per100)
            continue
        assignments = pd.read_parquet(folder / "assignments.parquet")
        assert assignments.case_id.is_unique
        assert len(assignments) == row.n
        lam = row["lambda"]
        c = lam*((assignments.label_eval==0)&(assignments.decision==1)) + ((assignments.label_eval==1)&(assignments.decision==0))
        np.testing.assert_allclose(100*c.mean(), row.cost_per100, atol=1e-10)
        expected = assignments.p_hat*assignments.estimated_fn + (1-assignments.p_hat)*lam*assignments.estimated_fp
        np.testing.assert_allclose(expected, assignments.expected_cost, atol=1e-10)
        np.testing.assert_allclose(expected.sum(), row.expected_assignment_cost, atol=1e-10)
        for log in logs:
            assert log["feasible"]
            batch = assignments[assignments.batch==log["batch"]]
            assert len(batch)>0
            h = np.array(log["capacities"])
            assert batch.worker.between(0,len(h)).all()
            actual = np.bincount(batch.worker, minlength=len(h)+1)[1:]
            assert (actual<=h).all()
            if any(v>0 for v in log["slack_values"].values()):
                assert not log.get("fairness_satisfied_without_slack",False)
            counts["batches"] += 1
        counts["complete_scenarios"] += 1
        counts["assignment_rows"] += len(assignments)
        if compare is not None and row.experiment=="main":
            other = compare / folder.relative_to(out) / "assignments.parquet"
            pd.testing.assert_frame_equal(assignments, pd.read_parquet(other), check_exact=True)
            counts["paired_main_assignments_identical"] += 1
    if counts["complete_scenarios"]==0:
        raise ValueError("No completed scenarios to verify")
    json_write(out / "audit/artifact_verification.json", counts)
    print(counts)


if __name__=="__main__":
    p=argparse.ArgumentParser()
    p.add_argument("--results",default="results/validation",type=Path)
    p.add_argument("--compare",type=Path)
    args=p.parse_args()
    verify(args.results,args.compare)

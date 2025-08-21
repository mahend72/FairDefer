"""End-to-end synthetic fixture verification. NEVER a BAF paper experiment."""
import argparse
from pathlib import Path
import copy

import numpy as np
import pandas as pd
import yaml

from fairdefer.experiments import run
from fairdefer.experts import FEATURES
from fairdefer.reporting import report
from fairdefer.utils import json_write


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", default="results/smoke")
    args = parser.parse_args()
    out = Path(args.output)
    out.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(919)
    n = 3200
    X = pd.DataFrame(rng.normal(size=(n,len(FEATURES))), columns=FEATURES)
    X["customer_age"] = rng.choice([20,30,40,50,60,70], n)
    X["income"] = rng.uniform(0.1,0.9,n)
    X["payment_type"] = rng.choice(["AA","BB","CC"],n)
    X["month"] = np.repeat(np.arange(8),n//8)
    X["fraud_bool"] = (rng.random(n) < 1/(1+np.exp(1.4 - X.credit_risk_score - X.income))).astype(int)
    data = out / "TOY_NOT_BAF.csv"
    if not data.exists():
        X.to_csv(data, index=False)
    cfg = yaml.safe_load(Path("configs/manuscript.yaml").read_text())
    cfg.update(data=str(data), output=str(out), protocol="synthetic_fixture_only", dataset_kind="toy",
               trials=2, optuna_trials=1, model_threads=1, experts=3, batch_size=50,
               alert_rates=[0.15], lambdas=[0.057])
    cfg["solver"].update(time_limit=20)
    cfg["fairness"].update(min_mass=1)
    cfg["pareto"] = dict(deferral=[0,0.1], cost=[0,0.1], concentration=[0.5,1.0])
    cfg["scalability"] = dict(batch_sizes=[50], experts=[3])
    json_write(out / "smoke_config.json", cfg)
    for experiment in ("main", "groups", "ablation", "pareto", "scalability", "capacities"):
        run(copy.deepcopy(cfg), experiment)
    report(out, "Fairdefer-manuscript.tex")


if __name__ == "__main__":
    main()

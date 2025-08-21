import argparse
from pathlib import Path
import yaml
from fairdefer.experiments import run


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("experiment", choices=["freeze", "main", "ablation", "groups", "capacities", "restricted", "pareto", "scalability"])
    parser.add_argument("--config", default="configs/manuscript.yaml")
    args = parser.parse_args()
    cfg = yaml.safe_load(Path(args.config).read_text())
    if cfg.get("dataset_kind") == "baf":
        from submission_scope import park_before_excluded_stage
        park_before_excluded_stage(cfg["output"], args.experiment)
    if cfg.get("dataset_kind") == "baf" and args.experiment in ("ablation", "groups", "capacities", "pareto", "scalability"):
        from main_stage_gate import wait_for_main_audit
        wait_for_main_audit(cfg["output"])
    run(cfg, args.experiment)

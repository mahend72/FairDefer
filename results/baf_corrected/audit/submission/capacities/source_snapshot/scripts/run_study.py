"""Run the preregistered BAF study in order, with durable stage logs/status."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import time
import shutil

import yaml
from fairdefer.utils import json_write


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/manuscript.yaml")
    args = parser.parse_args()
    cfg = yaml.safe_load(Path(args.config).read_text())
    if cfg.get("dataset_kind") != "baf":
        raise SystemExit("This entry point runs real BAF only")
    out = Path(cfg["output"])
    logs = out / "logs"
    logs.mkdir(parents=True, exist_ok=True)
    (out / "audit").mkdir(exist_ok=True)
    original = out / "audit/manuscript_before_results.tex"
    if not original.exists():
        shutil.copyfile("Fairdefer-manuscript.tex", original)
    state = {"pid": os.getpid(), "config": args.config, "started": time.time(), "stages": []}
    status_path = out / "study_status.json"
    py = sys.executable
    commands = [(exp, [py, "scripts/run_experiments.py", exp, "--config", args.config])
                for exp in ("main", "ablation", "groups", "capacities", "pareto", "scalability")]
    commands += [("artifacts_and_audit", [py, "scripts/generate_artifacts.py", "--results", str(out)]),
                 ("artifact_verification", [py, "scripts/verify_artifacts.py", "--results", str(out)]),
                 ("tests", [py, "-m", "pytest", "-q", "--junitxml="+str(out / "audit/tests.xml")]),
                 ("latex", [py, "scripts/build_paper.py", "--results", str(out)])]
    environment = {**os.environ, "MPLCONFIGDIR": "/tmp/fairdefer-mpl", "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": str(cfg["model_threads"])}
    for name, command in commands:
        state["active_stage"] = name
        state["stage_started"] = time.time()
        json_write(status_path, state)
        print(f"START {name} -> {logs / (name+'.log')}", flush=True)
        with (logs / (name + ".log")).open("a") as stream:
            result = subprocess.run(command, stdout=stream, stderr=subprocess.STDOUT, env=environment)
        state["stages"].append({"stage": name, "returncode": result.returncode,
                                 "elapsed_seconds": time.time()-state["stage_started"]})
        json_write(status_path, state)
        print(f"END {name} returncode={result.returncode}", flush=True)
        if result.returncode and not (out / "frozen.json").exists():
            state["active_stage"] = "failed_before_test"
            json_write(status_path, state)
            raise SystemExit(result.returncode)
    state["active_stage"] = "finished"
    state["finished"] = time.time()
    state["all_stages_passed"] = all(s["returncode"] == 0 for s in state["stages"])
    json_write(status_path, state)
    raise SystemExit(0 if state["all_stages_passed"] else 1)


if __name__ == "__main__":
    main()

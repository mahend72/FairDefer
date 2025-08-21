"""Write-once result inventories. Never fit, score, reroute or edit observations."""
import argparse
from collections import Counter
import csv
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time

from fairdefer.experiments import methods_for
from fairdefer.utils import digest, seed_for


def write_once(path, content):
    """Application-level immutability, not a filesystem/WORM guarantee."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        if path.read_bytes() != content:
            raise ValueError(f"Refusing to replace sealed evidence: {path}")
        return
    with path.open("xb") as stream:
        stream.write(content)


def seal_results(out, scope="main"):
    from baf_verification import expected_paths, PHASES
    out = Path(out)
    manifest = json.loads((out / "manifest.json").read_text())
    cfg = manifest["config"]
    if cfg.get("dataset_kind") != "baf":
        raise ValueError("Toy results cannot enter a BAF result seal")
    frozen = json.loads((out / "frozen.json").read_text())
    if frozen["manifest_sha256"] != digest(out / "manifest.json"):
        raise ValueError("Frozen manifest changed")
    for name, sha in manifest["source_sha256"].items():
        if digest(name) != sha:
            raise ValueError(f"Frozen experimental source changed: {name}")
    expected = expected_paths(cfg)
    if scope in PHASES:
        expected = {p for p in expected if p.startswith(f"raw/{scope}/")}
    elif scope != "all":
        raise ValueError("Unknown seal scope")
    observed = {str(p.relative_to(out)) for p in out.glob("raw/*/*/trial.csv")
                if scope == "all" or p.parent.parent.name == scope}
    if observed != expected:
        raise ValueError(f"Result set not accounted for: missing={len(expected-observed)}, unexpected={len(observed-expected)}")
    rows, hashes = [], {}
    for relative in sorted(expected):
        path = out / relative
        with path.open(newline="") as stream:
            records = list(csv.DictReader(stream))
        if len(records) != 1:
            raise ValueError(f"Expected exactly one trial record: {path}")
        row = records[0]
        phase = path.parent.parent.name
        if row["scenario"] != path.parent.name or row["experiment"] != phase:
            raise ValueError(f"Scenario identity mismatch: {path}")
        if int(row["seed"]) != seed_for(cfg["seed"], "trial", int(row["trial"])):
            raise ValueError(f"Trial seed mismatch: {path}")
        fair = dict(methods_for(cfg, phase))[row["method"]]
        logs = json.loads((path.parent / "solver.json").read_text())
        if not logs or not (path.parent / "batches.csv").exists():
            raise ValueError(f"Missing batch evidence: {path}")
        if row["complete"] not in ("True", "False"):
            raise ValueError(f"Invalid completion flag: {path}")
        if row["complete"] == "True" and not (path.parent / "assignments.parquet").exists():
            raise ValueError(f"Missing completed assignments: {path}")
        artifact_hashes = {str(p.relative_to(out)): digest(p)
                           for p in sorted(path.parent.iterdir()) if p.is_file()}
        hashes.update(artifact_hashes)
        rows.append({"scenario_id":row["scenario"], "trial_id":int(row["trial"]),
            "seed":int(row["seed"]), "experiment":phase, "method":row["method"],
            "alert_rate":float(row["alert_rate"]), "lambda":float(row["lambda"]),
            "grouping":row["grouping"], "capacity_regime":row["capacity_regime"],
            "fairness_configuration":asdict(fair), "raw_result_artifact":relative,
            "artifact_sha256":artifact_hashes,
            "complete":row["complete"] == "True",
            "solver_status_counts":dict(Counter(log["solver_status"] for log in logs)),
            "solver_runtime_seconds":float(row["solver_runtime"]),
            "batch_solver_records":logs,
            # Preserve exact CSV tokens, including blank/undefined metrics, not
            # a recalculated or rounded copy. Field names distinguish estimands.
            "raw_trial_values":row})
    payload = {"schema_version":1, "scope":scope, "planned_scenarios":len(expected),
        "accounted_scenarios":len(rows), "complete_scenarios":sum(r["complete"] for r in rows),
        "failed_scenarios":sum(not r["complete"] for r in rows),
        "manifest_sha256":digest(out / "manifest.json"), "frozen_sha256":digest(out / "frozen.json"),
        "dataset_sha256":manifest["data_sha256"], "scenarios":rows,
        "artifact_sha256":hashes,
        "interpretation":"Write-once checksum inventory, not evidence that every solve was optimal or that scientific validation passed. Raw CSV values are exact strings; empty/NaN values remain unavailable. Data-access and model-influence distinctions are in leakage_audit.json."}
    content = (json.dumps(payload, sort_keys=True, separators=(",", ":")) + "\n").encode()
    target = out / "audit" / f"{scope}_results_manifest.json"
    write_once(target, content)
    write_once(target.with_suffix(".sha256"), (hashlib.sha256(content).hexdigest()+"\n").encode())
    return target


def sealed_result_issues(out, scope):
    out = Path(out)
    target = out / "audit" / f"{scope}_results_manifest.json"
    try:
        if digest(target) != target.with_suffix(".sha256").read_text().strip():
            return [f"{scope} result seal checksum mismatch"]
        record = json.loads(target.read_text())
        if record["manifest_sha256"] != digest(out / "manifest.json") or record["frozen_sha256"] != digest(out / "frozen.json"):
            return [f"{scope} result seal provenance mismatch"]
        return [f"Sealed result changed: {name}" for name, sha in record["artifact_sha256"].items()
                if not (out / name).exists() or digest(out / name) != sha]
    except (OSError, ValueError, KeyError) as error:
        return [f"Missing/invalid {scope} result seal: {error}"]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, default=Path("results/baf_corrected"))
    parser.add_argument("--scope", choices=("main", "all", "ablation", "groups", "capacities", "pareto", "scalability"), default="main")
    parser.add_argument("--wait-for-main", action="store_true")
    parser.add_argument("--post-main-tests", action="store_true")
    args = parser.parse_args()
    if args.wait_for_main:
        print("Waiting for the existing controller's main stage; no evaluation is started or restarted.", flush=True)
        while True:
            try:
                state = json.loads((args.results / "study_status.json").read_text())
            except json.JSONDecodeError:
                # The unchanged controller writes its small status file in
                # place. A concurrent partial read is not an experiment retry.
                time.sleep(1)
                continue
            if any(s["stage"] == "main" for s in state.get("stages", [])):
                break
            if state.get("active_stage") in ("finished", "failed_before_test"):
                raise RuntimeError("Controller ended without an accounted main stage")
            time.sleep(30)
    print(seal_results(args.results, args.scope), flush=True)
    if args.post_main_tests:
        if args.scope != "main":
            raise ValueError("Post-main tests require the main result seal")
        log = args.results / "audit/main_evaluation_tests.log"
        with log.open("x") as stream:
            result = subprocess.run([sys.executable, "-m", "pytest", "-q",
                "--junitxml="+str(args.results / "audit/main_evaluation_tests.xml")],
                stdout=stream, stderr=subprocess.STDOUT)
        print(f"Post-main tests returncode={result.returncode}; {log}", flush=True)
        raise SystemExit(result.returncode)


if __name__ == "__main__":
    main()

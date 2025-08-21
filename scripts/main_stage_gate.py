"""Operational audit wait only; no experimental settings or computations."""
import json
from pathlib import Path
import time

from fairdefer.utils import digest


def wait_for_main_audit(out):
    out = Path(out)
    certificate = out / "audit/main_stage_certificate.json"
    failure = out / "audit/main_stage_failure.json"
    hold = out / "audit/main_stage_user_hold.json"
    announced = False
    hold_announced = False
    while True:
        if failure.exists():
            raise RuntimeError("Main-stage audit failed; see " + str(failure))
        if hold.exists():
            if not hold_announced:
                print("User-requested stop at the main-stage gate. No later experimental phase will run until the user authorizes release of main_stage_user_hold.json.", flush=True)
                hold_announced = True
            time.sleep(30)
            continue
        if certificate.exists():
            try:
                record = json.loads(certificate.read_text())
            except json.JSONDecodeError:
                time.sleep(1)
                continue
            if not record.get("main_stage_verified"):
                raise RuntimeError("Main-stage audit is not verified")
            if digest(out / "audit/main_results_manifest.json") != record["main_manifest_sha256"]:
                raise RuntimeError("Main seal differs from audit certificate")
            for name, sha in record["files"].items():
                if not Path(name).exists() or digest(name) != sha:
                    raise RuntimeError("Main audit evidence changed: " + name)
            return
        if not announced:
            print("Waiting for sealed main results, post-main tests and main-stage audit; later experiments have not started.", flush=True)
            announced = True
        time.sleep(30)

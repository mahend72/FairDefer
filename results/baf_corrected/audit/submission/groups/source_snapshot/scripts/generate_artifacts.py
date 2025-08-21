import argparse
import json
from pathlib import Path
from fairdefer.reporting import report
from baf_verification import verify_inputs, write_verification_report
from supplemental_audits import training_audit, dataset_description

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", default="results/baf_corrected")
    parser.add_argument("--manuscript", default="Fairdefer-manuscript.tex")
    parser.add_argument("--tables-only", action="store_true")
    args = parser.parse_args()
    out = Path(args.results)
    manifest = json.loads((out / "manifest.json").read_text())
    verified = verify_inputs(out) if manifest["config"].get("dataset_kind") == "baf" else None
    if verified is not None and (verified["errors"] or verified["unexpected_scenarios"]):
        write_verification_report(out, verified)
        raise SystemExit("Artifact generation blocked: BAF input verification failed; see audit/pairing_verification.json")
    # No paired statistic may be calculated before the common inputs pass audit.
    if verified is not None and not verified["inputs_verified"]:
        write_verification_report(out, verified)
        raise SystemExit("BAF evaluation not yet available; pending verification report written")
    snapshot = out / "audit/manuscript_before_results.tex"
    if verified is not None:
        from eo_reconciliation import write_contract
        write_contract(out)
        # Preserve the historical main-stage leakage receipt. Final replay gets
        # its own namespace, without overwriting the earlier retrospective audit.
        training_audit(out, audit_dir=out / "audit/full_training")
        dataset_description(out)
    report(out, snapshot if snapshot.exists() else args.manuscript, figures=not args.tables_only)
    if verified is not None:
        write_verification_report(out, verified)

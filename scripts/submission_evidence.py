"""Write-once submission evidence seal; NEVER represents the original full study."""
import argparse
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import subprocess
import xml.etree.ElementTree as ET

from fairdefer.utils import digest
from lock_evaluation_results import write_once, sealed_result_issues
from submission_scope import load_decision
from submission_phase_audit import verify_certificate

REQUIRED = (
    "audit/submission_verification_report.md", "audit/submission_claim_audit.md",
    "audit/submission_claim_audit.csv", "audit/submission_claim_review.json",
    "audit/submission_preseal_tests.xml", "submission/processed/trials.csv",
    "submission/processed/summary.csv", "submission/figures/eo_reliability.pdf",
    "submission/figures/eo_scatter_source.csv", "submission/tables/main_costs.tex",
    "submission/tables/operating_points.tex", "submission/tables/ablation.tex",
    "submission/tables/group_sensitivity.tex", "submission/tables/capacity_sensitivity.tex",
    "submission/tables/eo_reliability.tex", "submission/tables/calibration.tex",
    "submission/tables/solver_behaviour.tex",
    "submission/facts.tex", "submission/results.tex", "submission/processed/prose_facts.json",
    "audit/submission_consistency_preseal.json",
    "submission/processed/group_sizes.csv",
)


def submission_manifest_issues(out):
    out = Path(out)
    path = out / "submission_evidence_manifest.json"
    if not path.exists():
        return ["Missing submission evidence manifest; no submission manuscript authorization"]
    try:
        record = json.loads(path.read_text())
        issues = []
        if digest(path) != path.with_suffix(".sha256").read_text().strip():
            issues.append("Submission manifest checksum mismatch")
        if record.get("scope") != "deadline_amended_submission" or record.get("original_full_study_complete") is not False:
            issues.append("Submission seal misrepresents scope")
        inventory = record.get("artifact_sha256", {})
        for name in REQUIRED:
            if name not in inventory:
                issues.append("Submission seal missing required evidence: " + name)
        for name, expected in inventory.items():
            if not (out / name).is_file() or digest(out / name) != expected:
                issues.append("Submission evidence changed: " + name)
        for name, expected in record.get("external_evidence_sha256", {}).items():
            if not Path(name).is_file() or digest(name) != expected:
                issues.append("Submission input/provenance changed: " + name)
        for phase in record["included_phases"]:
            actual = {str(p.relative_to(out)) for p in out.glob(f"raw/{phase}/*/trial.csv")}
            sealed = {p for p in inventory if p.startswith(f"raw/{phase}/") and p.endswith("/trial.csv")}
            if actual != sealed:
                issues.append("Included phase identities changed: " + phase)
        if "pareto" in record["included_phases"]:
            issues.append("Excluded Pareto entered submission evidence")
        included = record["included_phases"]
        required_phases = {"main", "ablation", "groups", "capacities"}
        if (not required_phases.issubset(included) or len(included) != len(set(included))
                or set(included) - required_phases - {"scalability"}):
            issues.append("Submission phase coverage is invalid")
        if "pareto" not in record.get("omitted_phases", {}):
            issues.append("Original Pareto omission is not disclosed")
        planned = {"main":1200, "ablation":750, "groups":600, "capacities":600, "scalability":500}
        for phase in included:
            counts = record.get("phase_outcomes", {}).get(phase, {})
            if (counts.get("planned_scenarios") != planned.get(phase)
                    or counts.get("accounted_scenarios") != planned.get(phase)
                    or counts.get("complete_scenarios", 0) + counts.get("failed_scenarios", 0) != planned.get(phase)):
                issues.append("Incomplete planned denominator: " + phase)
        return issues
    except (OSError, ValueError, KeyError) as error:
        return ["Invalid submission manifest: " + str(error)]


def seal_submission(out):
    out = Path(out)
    target = out / "submission_evidence_manifest.json"
    if target.exists():
        issues = submission_manifest_issues(out)
        if issues:
            raise ValueError("; ".join(issues))
        return target
    decision = load_decision(out)
    missing = [name for name in REQUIRED if not (out / name).is_file()]
    if missing:
        raise ValueError("Submission evidence is not ready: " + ", ".join(missing))
    choice_path = out / "audit/submission/scalability_scope_decision.json"
    choice = json.loads(choice_path.read_text())
    included = list(decision["included_required"])
    omitted = dict(decision["omitted"])
    if choice["decision"] == "RUN_FULL_FROZEN_GRID":
        included.append("scalability")
        if not (out / "submission/tables/scalability.tex").exists():
            raise ValueError("Included scalability table is missing")
    elif choice["decision"] == "OMIT_ENTIRE_CLASS":
        omitted["scalability"] = choice["reason"]
    else:
        raise ValueError("Unknown scalability scope decision")
    from validate_frozen_predictions import verify_main
    from eo_reconciliation import accepted_evidence
    verify_main(out)
    accepted_evidence(out)
    certificates = {p:verify_certificate(out, p) for p in included if p != "main"}
    review = json.loads((out / "audit/submission_claim_review.json").read_text())
    if not review.get("all_empirical_claims_reviewed") or review.get("unclassified_claims", 1):
        raise ValueError("Complete submission-specific claim reconciliation is required")
    if review["claim_audit_sha256"] != digest(out / "audit/submission_claim_audit.csv"):
        raise ValueError("Claim reconciliation differs from its reviewed artifact")
    if review["reviewed_manuscript_sha256"] != digest("Fairdefer-manuscript.tex"):
        raise ValueError("Manuscript changed before the submission evidence gate")
    consistency=json.loads((out/"audit/submission_consistency_preseal.json").read_text())
    if not consistency.get("passed") or consistency.get("issues"):
        raise ValueError("Submission aggregation/table/figure consistency audit failed")
    suites = ET.parse(out / "audit/submission_preseal_tests.xml").getroot().findall("testsuite")
    test_counts = {k:sum(int(s.attrib.get(k,0)) for s in suites) for k in ("tests","failures","errors","skipped")}
    if not suites or not test_counts["tests"] or any(test_counts[k] for k in ("failures","errors","skipped")):
        raise ValueError("Full submission pre-seal tests did not all pass")
    test_time = (out / "audit/submission_preseal_tests.xml").stat().st_mtime
    if any((out / name).stat().st_mtime > test_time for name in REQUIRED
           if name != "audit/submission_preseal_tests.xml"):
        raise ValueError("Submission tests predate final required evidence; run the full suite after report generation")
    inventory, external, outcomes = {}, {}, {}
    for phase in included:
        errors = sealed_result_issues(out, phase)
        if errors:
            raise ValueError("; ".join(errors))
        p = out / f"audit/{phase}_results_manifest.json"
        raw = json.loads(p.read_text())
        inventory.update(raw["artifact_sha256"])
        inventory[str(p.relative_to(out))] = digest(p)
        inventory[str(p.with_suffix(".sha256").relative_to(out))] = digest(p.with_suffix(".sha256"))
        outcomes[phase] = {k:raw[k] for k in ("planned_scenarios","accounted_scenarios","complete_scenarios","failed_scenarios")}
    main_cert = json.loads((out / "audit/main_stage_certificate.json").read_text())
    for name, expected in main_cert["files"].items():
        inventory[str(Path(name).resolve().relative_to(out.resolve()))] = expected
    for certificate in certificates.values():
        inventory.update(certificate["artifact_sha256"])
    files = {out / name for name in REQUIRED}
    files.update(out / name for name in ("manifest.json","frozen.json","audit/main_stage_certificate.json",
        "audit/submission_scope_decision.json","audit/submission_scope_decision.sha256",
        "audit/eo_reconciliation.md","audit/eo_reconciliation.json"))
    for folder in ("models","submission","audit/prediction_validation","audit/observed_failures","audit/submission"):
        files.update(p for p in (out / folder).rglob("*") if p.is_file()
                     and p.name not in ("stage_runner.lock","stage_status.json"))
    for path in files:
        inventory[str(path.relative_to(out))] = digest(path)
    # Keep fitted/input provenance, rather than relying only on raw-result hashes.
    for phase in certificates:
        evidence = json.loads((out / "audit/submission" / phase / "audit/input_evidence_sha256.json").read_text())
        for name, expected in evidence.items():
            path = Path(name)
            if digest(path) != expected:
                raise ValueError("Verified input changed: " + name)
            try:
                inventory[str(path.resolve().relative_to(out.resolve()))] = expected
            except ValueError:
                external[name] = expected
    external.update({str(p):digest(p) for p in Path("scripts").glob("*.py")})
    external.update({str(p):digest(p) for p in Path("tests").glob("*.py")})
    external[decision["amendment_path"]] = decision["amendment_sha256"]
    external["configs/manuscript.yaml"] = decision["config_file_sha256"]
    for name in ("README.md","requirements.lock","pyproject.toml","docs/submission_reproduction.md",
                 "docs/submission_editorial_review.md","docs/submission_manuscript_plan.tex"):
        external[name]=digest(name)
    manifest = json.loads((out / "manifest.json").read_text())
    git = subprocess.run(["git","rev-parse","HEAD"], capture_output=True, text=True)
    record = {"schema_version":1, "scope":"deadline_amended_submission",
        "created_utc":datetime.now(timezone.utc).isoformat(),
        "original_full_study_complete":False, "original_planned_evaluations":13400,
        "included_phases":included, "omitted_phases":omitted, "phase_outcomes":outcomes,
        "included_planned_evaluations":sum(r["planned_scenarios"] for r in outcomes.values()),
        "all_failures_retained":True, "trial_counts":"Metric-specific available n and planned n retained; no imputation",
        "main_manifest_sha256":decision["main_manifest_sha256"], "eo_manifest_sha256":decision["eo_manifest_sha256"],
        "scope_decision_sha256":digest(out / "audit/submission_scope_decision.json"),
        "configuration":manifest["config"], "environment":manifest.get("environment"),
        "trial_seeds":sorted({int(r["seed"]) for phase in included
            for r in json.loads((out / f"audit/{phase}_results_manifest.json").read_text())["scenarios"]}),
        "dataset_sha256":manifest["data_sha256"], "tests":test_counts,
        "git_commit":git.stdout.strip() if git.returncode==0 else None,
        "git_unavailable_reason":git.stderr.strip() if git.returncode else None,
        "artifact_sha256":inventory, "external_evidence_sha256":external,
        "submission_ready":False,
        "next_gate":"Evidence-based manuscript replacement, complete post-update tests/consistency review, then separate packaging checks"}
    content = (json.dumps(record, sort_keys=True, indent=2)+"\n").encode()
    write_once(target, content)
    write_once(target.with_suffix(".sha256"), (hashlib.sha256(content).hexdigest()+"\n").encode())
    return target


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, default=Path("results/baf_corrected"))
    parser.add_argument("--verify-only", action="store_true")
    args = parser.parse_args()
    if args.verify_only:
        errors = submission_manifest_issues(args.results)
        print(json.dumps({"issues":errors}))
        raise SystemExit(bool(errors))
    path = seal_submission(args.results)
    print(path, digest(path))

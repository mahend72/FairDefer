"""Derive EO/calibration audits from sealed saved outputs, without model scoring.

This is a reporting extension, not a new experimental configuration. Correlations,
eligibility, binning and CIs use the frozen definitions. Outputs live outside the
sealed main-stage namespace and are write-once.
"""
import argparse
from datetime import datetime, timezone
import io
import json
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from fairdefer.metrics import calibration, confidence_interval, correlations, gap
from fairdefer.reporting import KEYS
from fairdefer.utils import digest
from lock_evaluation_results import sealed_result_issues, write_once


def batch_details(frame, delta, min_mass):
    groups = []
    for group, f in frame.groupby("group", sort=True):
        mass = float(f.p_hat.sum())
        positive = f.label_eval.eq(1)
        groups.append({"group": int(group), "n": len(f),
            "expected_positive_mass": mass, "positive_n": int(positive.sum()),
            "expected_tpr": float((f.p_hat * (1 - f.estimated_fn)).sum() / max(mass, delta)),
            "realised_tpr": float(f.loc[positive, "decision"].mean()) if positive.any() else np.nan,
            "eligible": mass >= min_mass})
    eligible = [g for g in groups if g["eligible"]]
    reason = "included"
    if len(eligible) < 2:
        reason = "fewer than two expected-mass-eligible groups"
    elif any(g["positive_n"] == 0 for g in eligible):
        reason = "an eligible group has no realised positives"
    return groups, {"expected_eo": gap([g["expected_tpr"] for g in eligible]),
                    "realised_eo": gap([g["realised_tpr"] for g in eligible]),
                    "included": reason == "included", "reason": reason}


def weighted_brier(frame):
    """Brier is additive over disjoint groups; ECE is not."""
    return float(np.average(frame.brier, weights=frame.n))


def verify_main(out):
    issues = sealed_result_issues(out, "main")
    cert = json.loads((out / "audit/main_stage_certificate.json").read_text())
    if not cert.get("main_stage_verified"):
        issues.append("Main stage not verified")
    if digest(out / "audit/main_results_manifest.json") != cert["main_manifest_sha256"]:
        issues.append("Main certificate/seal mismatch")
    issues.extend("Changed main audit artifact: " + name for name, sha in cert["files"].items()
                  if not Path(name).exists() or digest(name) != sha)
    if issues:
        raise ValueError("; ".join(issues))


def run(out):
    verify_main(out)
    target = out / "audit/prediction_validation"
    receipt = target / "manifest.json"
    if receipt.exists():
        record = json.loads(receipt.read_text())
        for name, sha in record["artifact_sha256"].items():
            if digest(target / name) != sha:
                raise ValueError("Changed prediction-validation output: " + name)
        print("Existing write-once prediction audit verified; no regeneration.")
        return
    manifest = json.loads((out / "manifest.json").read_text())
    cfg = manifest["config"]
    frozen = json.loads((out / "audit/main_results_manifest.json").read_text())
    if frozen["planned_scenarios"] != 1200 or frozen["failed_scenarios"]:
        raise ValueError("This audit requires the accepted complete main stage")
    target.mkdir(parents=True, exist_ok=True)
    batches, group_rows, cal_rows, overall_rows = [], [], [], []
    source_hashes = {}
    delta, min_mass = cfg["fairness"]["delta"], cfg["fairness"]["min_mass"]
    for item in frozen["scenarios"]:
        trial_path = out / item["raw_result_artifact"]
        row = pd.read_csv(trial_path).iloc[0]
        identity = {k: row[k] for k in KEYS + ["trial", "seed", "scenario"]}
        folder = trial_path.parent
        saved = pd.read_csv(folder / "batches.csv").set_index("batch")
        assignment = pd.read_parquet(folder / "assignments.parquet")
        for batch, frame in assignment.groupby("batch", sort=True):
            details, metrics = batch_details(frame, delta, min_mass)
            for metric in ("expected_eo", "realised_eo"):
                np.testing.assert_allclose(metrics[metric], saved.loc[batch, metric], atol=1e-12, rtol=1e-9, equal_nan=True)
            batches.append({**identity, "batch": int(batch), "n": len(frame), **metrics,
                "source_artifact": str(folder / "assignments.parquet")})
            group_rows.extend({**identity, "batch": int(batch), **g} for g in details)
        # The same risk estimates are shared by methods. Read one already-verified
        # saved method per trial/regime, not eight duplicate calibration samples.
        if row.method != "OC":
            continue
        key = f"t{int(row.trial):02d}_ar{row.alert_rate:g}_l{row['lambda']:g}_j{int(row.experts)}"
        path = out / "models" / key / "calibration.csv"
        cal = pd.read_csv(path)
        source_hashes[str(path)] = digest(path)
        cal["source_artifact"] = str(path)
        cal_rows.append(cal)
        common = {k: row[k] for k in ("trial", "seed", "alert_rate", "lambda", "experts")}
        overall_rows.append({**common, "scope": "alerts", **calibration(assignment.label_eval, assignment.p_hat),
            "ece_status": "available from saved alerted predictions", "source_artifact": str(folder / "assignments.parquet")})
        whole = cal[(cal.grouping == "age") & (cal.scope == "all_test")]
        if int(whole.n.sum()) != 96843:
            raise ValueError("Full-test calibration group counts disagree with final test receipt")
        overall_rows.append({**common, "scope": "all_test", "n": int(whole.n.sum()),
            "brier": weighted_brier(whole), "ece": np.nan,
            "ece_status": "NOT RECORDED: whole-test predictions/bin statistics were not retained; group ECE cannot be averaged",
            "source_artifact": str(path)})
    frame = pd.DataFrame(batches)
    correlation_rows = []
    for key, f in frame.groupby(KEYS, dropna=False):
        stats = correlations(f.expected_eo, f.realised_eo)
        assert stats["n"] == int(f.included.sum())
        correlation_rows.append({**dict(zip(KEYS, key)), **stats, "total_batches": len(f),
            "excluded_batches": int((~f.included).sum()),
            "exclusion_reasons": json.dumps(f.loc[~f.included, "reason"].value_counts().to_dict(), sort_keys=True),
            "correlation_status": "defined" if np.isfinite(stats["pearson"]) else "insufficient batches or constant input"})
    cal = pd.concat(cal_rows, ignore_index=True)
    overall = pd.DataFrame(overall_rows)
    summaries = []
    for kind, data, keys in (("group", cal, ["alert_rate", "lambda", "experts", "grouping", "scope", "group"]),
                             ("overall", overall, ["alert_rate", "lambda", "experts", "scope"])):
        for key, f in data.groupby(keys, dropna=False):
            if len(f) != cfg["trials"] or f.trial.nunique() != cfg["trials"]:
                raise ValueError("Incomplete or duplicate calibration trial set")
            result = {"level": kind, **dict(zip(keys, key)), "trials": len(f),
                      "sample_n_min": int(f.n.min()), "sample_n_max": int(f.n.max())}
            for metric in ("ece", "brier"):
                result.update({metric + "_" + k: v for k, v in confidence_interval(f[metric]).items()})
            summaries.append(result)
    outputs = {"eo_batches.csv": frame, "eo_group_counts_mass.csv": pd.DataFrame(group_rows),
        "eo_correlations.csv": pd.DataFrame(correlation_rows), "calibration_group_trials.csv": cal,
        "calibration_overall_trials.csv": overall, "calibration_summary.csv": pd.DataFrame(summaries)}
    for name, data in outputs.items():
        write_once(target / name, data.to_csv(index=False).encode())
    # Facet by operating regime; no pooled correlation is introduced.
    fig, axes = plt.subplots(2, 3, figsize=(12, 7), layout="constrained")
    for ax, ((ar, lam), f) in zip(axes.flat, frame.groupby(["alert_rate", "lambda"], sort=True)):
        for method, part in f[f.included].groupby("method", sort=True):
            ax.scatter(part.expected_eo, part.realised_eo, s=5, alpha=.25, label=method)
        ax.set(title=f"Nominal alert regime {ar:g}; lambda {lam:g}",
               xlabel="Expected EO gap (eligible groups)", ylabel="Realised EO gap (same groups)")
    axes.flat[0].legend(fontsize=5)
    image = io.BytesIO()
    fig.savefig(image, format="pdf", metadata={"CreationDate": None, "ModDate": None})
    plt.close(fig)
    write_once(target / "eo_reliability.pdf", image.getvalue())
    note = """# Frozen-prediction validation

Derived only from saved sealed-main assignments and model calibration records.
No fitting, recalibration, model prediction call, routing solve or experiment retry.
EO uses the frozen expected-positive-mass eligibility and denominator floor;
realised EO uses those same eligible groups. All excluded batches and group
positive counts/masses are retained. Correlations are per method and operating
regime, not pooled across regimes. No correlation CI was predefined.

Calibration uses ten equal-width bins. Group-wise whole-test and alerted-set
ECE/Brier were saved during final evaluation. Overall alerted-set values are
replayed from saved predictions. Overall whole-test Brier is reconstructed from
disjoint age-group Brier scores weighted by sample counts. Overall whole-test
ECE is unavailable: full-test per-case scores/bin statistics were not saved.
Group ECEs are not averaged, and test predictions are not regenerated.

Student-t 95% intervals use the existing confidence_interval function over all
25 predefined trials. These describe simulation/model variability on fixed BAF
examples, not independent-dataset sampling uncertainty. Repeated examples across
trials also limit interpretation of the descriptive EO correlations.

The main seal is checked before and after derivation. No main raw/aggregate/audit
file or manuscript is written. This report does not certify the unfinished full
study or authorize empirical manuscript replacement.
"""
    write_once(target / "README.md", note.encode())
    verify_main(out)
    record = {"created_utc": datetime.now(timezone.utc).isoformat(),
        "main_manifest_sha256": digest(out / "audit/main_results_manifest.json"),
        "source_sha256": {__file__: digest(__file__)}, "calibration_input_sha256": source_hashes,
        "delta": delta, "min_mass": min_mass, "calibration_bins": 10,
        "total_batches": len(frame), "eligible_batches": int(frame.included.sum()),
        "excluded_batches": int((~frame.included).sum()), "pooled_correlation": "not predefined; not calculated",
        "main_unchanged_before_and_after": True,
        "artifact_sha256": {p.name: digest(p) for p in sorted(target.iterdir()) if p.is_file()}}
    write_once(receipt, (json.dumps(record, indent=2, sort_keys=True) + "\n").encode())
    write_once(receipt.with_suffix(".sha256"), (digest(receipt) + "\n").encode())
    print(json.dumps({k: record[k] for k in ("total_batches", "eligible_batches", "excluded_batches", "main_unchanged_before_and_after")}))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, default=Path("results/baf_corrected"))
    run(parser.parse_args().results)

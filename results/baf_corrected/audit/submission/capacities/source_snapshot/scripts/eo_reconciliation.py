"""Preserve the accepted EO analysis and distinguish two empirical questions.

Reporting only: never computes new predictions, selects a regime, filters new
batches, changes a metric, fits a model or modifies the manuscript.
"""
import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from fairdefer.reporting import KEYS
from fairdefer.utils import digest
from lock_evaluation_results import write_once

# Identity of the already-validated evidence accepted by the user, not a target
# coefficient or a data-dependent choice of seed/configuration.
ACCEPTED_EO_SHA256 = "1749a27084459b2a289cb0dd6ba22fbeb73d5612eb7dd7621f8a05d19cebd12e"
POPULATION_KEYS = KEYS + ["trial", "batch"]


def assert_same_population(original, retained):
    for frame in (original, retained):
        if frame.duplicated(POPULATION_KEYS).any():
            raise ValueError("Duplicate EO batch identity")
    left = original.set_index(POPULATION_KEYS).sort_index()
    right = retained.set_index(POPULATION_KEYS).sort_index()
    if not left.index.equals(right.index):
        raise ValueError("EO batch population changed")
    for field in ("included", "reason", "n"):
        if not left[field].equals(right[field]):
            raise ValueError("EO eligibility/exclusion metadata changed: " + field)
    for field in ("expected_eo", "realised_eo"):
        np.testing.assert_allclose(left[field], right[field], rtol=1e-9, atol=1e-12, equal_nan=True)
    return {"total_batches": len(right), "eligible_batches": int(right.included.sum()),
            "excluded_batches": int((~right.included).sum()),
            "exclusion_reasons": right.loc[~right.included, "reason"].value_counts().to_dict()}


def accepted_evidence(out):
    out = Path(out)
    root = out / "audit/prediction_validation"
    path = root / "manifest.json"
    if digest(path) != ACCEPTED_EO_SHA256 or path.with_suffix(".sha256").read_text().strip() != ACCEPTED_EO_SHA256:
        raise ValueError("Accepted EO seal changed; stop, do not reinterpret/recompute")
    record = json.loads(path.read_text())
    for name, sha in record["artifact_sha256"].items():
        if digest(root / name) != sha:
            raise ValueError("Accepted EO/calibration artifact changed: " + name)
    if digest(out / "audit/main_results_manifest.json") != record["main_manifest_sha256"]:
        raise ValueError("Main seal no longer matches accepted EO evidence")
    cert = json.loads((out / "audit/main_stage_certificate.json").read_text())
    paths = [out / "audit/main_stage/audit/eo_batch_eligibility.csv",
             out / "audit/main_stage/paired_tradeoffs.csv"]
    for p in paths:
        # Certificate paths are relative to the original repository working dir.
        candidates = [name for name in cert["files"] if Path(name).resolve() == p.resolve()]
        if len(candidates) != 1 or digest(p) != cert["files"][candidates[0]]:
            raise ValueError("Sealed main comparison input changed: " + str(p))
    counts = assert_same_population(pd.read_csv(paths[0]), pd.read_csv(root / "eo_batches.csv"))
    for key in ("total_batches", "eligible_batches", "excluded_batches"):
        if counts[key] != record[key]:
            raise ValueError("EO population disagrees with accepted seal: " + key)
    cfg = json.loads((out / "manifest.json").read_text())["config"]
    if record["delta"] != cfg["fairness"]["delta"] or record["min_mass"] != cfg["fairness"]["min_mass"]:
        raise ValueError("EO denominator/eligibility changed")
    return record, counts, pd.read_csv(root / "eo_correlations.csv"), pd.read_csv(paths[1])


def reliability_claim(out):
    """The user's accepted evidence adjudication; no new closeness cutoff/test."""
    _, counts, corr, _ = accepted_evidence(out)
    proposed = corr[corr.method.isin(["FairDefer-0.02", "FairDefer-0.05"])]
    return {"Manuscript claim": "expected EO closely tracks realised EO",
        "Existing value": "closely tracks; see the original all-batches correlation table",
        "Generated BAF value": (
            f"All {len(proposed)} predefined FairDefer method/regime strata: Pearson "
            f"{proposed.pearson.min():.6g} to {proposed.pearson.max():.6g}; Spearman "
            f"{proposed.spearman.min():.6g} to {proposed.spearman.max():.6g}. "
            f"All-method analysis retains {counts['eligible_batches']} eligible records and "
            f"{counts['excluded_batches']} predefined exclusions. No pooled coefficient was computed."),
        "Difference": "Weak/negative batchwise proxy reliability is distinct from average realised EO reductions versus baselines. The original pooled numbers do not define a matching predefined estimand; no numerical pooled difference is invented.",
        "Supported?": "CONTRADICTED: accepted sealed EO analysis; descriptive evidence, not a significance test",
        "Source artifact": str(Path(out) / "audit/prediction_validation/eo_correlations.csv")}


def write_contract(out):
    out = Path(out)
    record, counts, corr, pairs = accepted_evidence(out)
    from baf_verification import md_table
    to_deccaf = pairs[pairs.baseline == "DeCCaF"].copy()
    if not to_deccaf.comparison_valid.all():
        raise ValueError("Main pairing audit does not authorize comparison A")
    path = out / "audit/eo_reconciliation.md"
    lines = ["# EO evidence reconciliation (not full-study completion)", "",
        "## A. Mean realised EO relative to a baseline", "",
        "The following are the sealed paired main-stage contrasts against DeCCaF. Negative differences mean lower realised EO. These descriptive differences do not establish batchwise proxy reliability or statistical significance.",
        md_table(to_deccaf[["alert_rate", "lambda", "method", "complete_pairs", "delta_eo_difference_mean", "delta_eo_difference_ci95_half"]]),
        "", "## B. Expected versus realised EO within batches", "",
        "This is a different empirical question. Every predefined method/regime stratum, including undefined correlations, is retained below; no pooled correlation is added.",
        md_table(corr), "", "## Unchanged definitions and population", "",
        "Expected positive mass is sum(p_hat) within group; expected TPR is sum(p_hat * (1 - selected_worker_FN_probability)) / max(sum(p_hat), delta). Eligibility requires group mass >= m. Expected EO is max minus min expected TPR over eligible groups. Realised TPR uses the saved final decisions among actual positives in those same eligible groups; realised EO is their max-minus-min gap.",
        f"Frozen delta={record['delta']}; m={record['min_mass']}. Total batch records={counts['total_batches']}; eligible={counts['eligible_batches']}; excluded={counts['excluded_batches']}. Exclusion reasons: {json.dumps(counts['exclusion_reasons'], sort_keys=True)}.",
        "The complete batch identities, inclusion flags, exclusion reasons, sample counts and both gaps were compared against the earlier sealed main-stage eligibility audit. No added/dropped batch, changed eligibility or changed metric was allowed. This is artifact-based evidence, not an operating-system proof of every action.",
        "Scatter source: prediction_validation/eo_batches.csv. Group masses/positive counts: prediction_validation/eo_group_counts_mass.csv. Figure: prediction_validation/eo_reliability.pdf. Analysis strata are the frozen reporting KEYS; no correlation CI or significance test was added.",
        "", "## Claim reconciliation", "", md_table(pd.DataFrame([reliability_claim(out)])),
        "The final qualitative claim status is CONTRADICTED. This must not be downgraded merely because comparison A shows average realised-EO reductions. Existing manuscript coefficients remain untouched until the full-study gate; no comparable pooled replacement coefficient is available under the predefined analysis.",
        "", "## Calibration limitation", "", "Overall whole-test ECE: **Not available from retained frozen outputs**. Available group metrics and overall alerted metrics are retained; whole-test Brier is reconstructible by sample weighting. Group ECEs are not averaged. No test rescoring, recalibration or experiment rerun is performed.",
        "", "## Seals", "", f"Accepted EO/calibration manifest SHA256: `{ACCEPTED_EO_SHA256}`. Main manifest SHA256: `{record['main_manifest_sha256']}`.",
        "This document does not authorize manuscript edits, does not seal an incomplete full study, and does not change the frozen experimental sequence."]
    write_once(path, ("\n\n".join(lines) + "\n").encode())
    payload = {**counts, "prediction_validation_sha256": ACCEPTED_EO_SHA256,
        "main_manifest_sha256": record["main_manifest_sha256"],
        "same_population_as_sealed_main": True, "new_filtering_or_pooling": False,
        "qualitative_reliability_claim_status": "CONTRADICTED",
        "report_sha256": digest(path), "audit_source_sha256": digest(__file__),
        "overall_whole_test_ece": "Not available from retained frozen outputs"}
    write_once(out / "audit/eo_reconciliation.json", (json.dumps(payload, sort_keys=True, indent=2) + "\n").encode())
    print(json.dumps(counts))


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", type=Path, default=Path("results/baf_corrected"))
    write_contract(parser.parse_args().results)

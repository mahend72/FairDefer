"""Replace empirical tables/prose only after complete, verified BAF artifacts."""
import argparse
from pathlib import Path
import re

from build_paper import preflight, integrate
from fairdefer.utils import digest, json_write


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--results", default="results/baf_corrected", type=Path)
    args = parser.parse_args()
    manuscript = Path("Fairdefer-manuscript.tex")
    issues, cfg = preflight(args.results, manuscript)
    # Bibliography/toolchain availability affects PDF compilation, not validity
    # of already generated empirical tables.
    issues = [i for i in issues if not i.startswith(("Missing original publication asset", "No latexmk"))]
    if issues:
        raise SystemExit("Empirical replacement blocked:\n" + "\n".join(issues))
    archive = args.results / "audit/manuscript_before_results.tex"
    if not archive.exists():
        raise SystemExit("Missing immutable pre-results manuscript snapshot")
    if (args.results / "audit/manuscript_update.json").exists():
        print("Already integrated; keeping the existing manuscript")
        return
    # Preserve approved methodological corrections made after the audit snapshot.
    review = integrate(args.results, manuscript, cfg)
    text = review.read_text()
    text = re.sub(r"\\par\\noindent\\textbf\{Experimental review draft:\}.*?\\par\n", "", text, flags=re.S)
    replacements = [
        (r"(?m)^As per Table.*?(?=\n\n)",
         r"Table~\ref{tab:main_costs_merged} reports realised cost and paired win rates for every predeclared operating regime. The optimisation objective uses estimated errors; optimality for that objective does not imply minimum realised test cost. All reported differences and confidence intervals are computed from the retained trial-level observations."),
        (r"(?m)^Table~\\ref\{tab:cost_fairness_tradeoff\} reports.*?(?=\n\n)",
         r"Table~\ref{tab:cost_fairness_tradeoff} reports the realised fairness--utility comparison at alert rate 0.15 and cost ratio 0.285. Expected fairness constraints are evaluated separately from realised disparities. Positive slack and integer-rounding violations are retained in the solver artifacts; a configured tolerance is not reported as an achieved realised EO gap."),
        (r"(?m)^Table~\\ref\{tab:group_def\} shows.*?(?=\n\n)",
         r"Table~\ref{tab:group_def} compares age and synthetic stress groups in the same predeclared operating regime. Group construction uses features and fixed random seeds, never test outcomes. Differences in realised cost and routing disparities are computed directly from each trial's assignments."),
        (r"(?m)^Table~\\ref\{tab:ablation\} isolates.*?(?=\n\n)",
         r"Table~\ref{tab:ablation} isolates the routing safeguards with EO disabled. Deferral and cost constraints compare groups with batch averages; the reported disparities compare pairs of groups. Consultation constraints divide by all group alerts, whereas the reported concentration divides by human deferrals. These different denominators must be considered when interpreting the ablations."),
        (r"(?m)^Table~\\ref\{tab:runtime_scaling\} reports.*?(?=\n\n)",
         r"Table~\ref{tab:runtime_scaling} reports measured CP-SAT runtime, optimality gaps and feasible/optimal fractions. Runtime is measured on the execution environment recorded in the manifest, excluding model training. A feasible incumbent at the time limit is distinguished from a proven optimum; failed attempts are retained."),
        (r"(?m)^We evaluate the end-to-end alert--review pipeline using realised.*?(?=\n\n)",
         r"The following tables and figures are generated from the corrected BAF temporal study. Utility uses final realised decisions, while optimisation costs and expected fairness use frozen model estimates. Confidence intervals are two-sided Student-t intervals over 25 trial-level observations, conditional on this dataset and simulated expert environment."),
    ]
    for pattern, replacement in replacements:
        text, count = re.subn(pattern, lambda _: replacement, text, flags=re.S)
        if count != 1:
            raise ValueError(f"Expected one empirical paragraph, found {count}: {pattern}")
    text = text.replace("The frontier exhibits steep initial gains (mild constraints yield large fairness improvements at small cost) followed by diminishing returns.",
        "The plotted frontier is computed from the generated paired-trial contrasts over the complete predeclared grid; it is descriptive test analysis and is not used to retune the pipeline.")
    text = re.sub(r"Table~\\ref\{tab:eo_reliability_short\} shows that.*?This supports using EO-in-expectation as a practical routing-time surrogate in our setting\.",
        lambda _: r"Table~\ref{tab:eo_reliability_short} reports the measured group calibration and correlations. Correlations are descriptive because trials share test cases; undefined coefficients are not treated as evidence of agreement. These measurements assess, rather than assume, reliability under temporal drift.", text, flags=re.S)
    text = re.sub(r"Experiments on the BAF fraud dataset under temporal drift with a simulated pool of heterogeneous experts show.*?expected cost\.",
        "We evaluate the framework on BAF under temporal drift with simulated heterogeneous experts, reporting realised utility, outcome and routing disparities, calibration, slack and measured computational performance from reproducible artifacts.", text)
    text = text.replace("On BAF under temporal drift with simulated experts, \\textsc{FairDefer} reduces outcome and routing disparities with only modest cost increase and practical CP-SAT runtimes.",
        "The generated BAF results quantify realised utility and disparities under temporal drift with simulated experts; solver evidence distinguishes feasible incumbents, slack violations and proven optima.")
    manuscript.write_text(text)
    json_write(args.results / "audit/manuscript_update.json", {
        "source_snapshot": str(archive), "source_sha256": digest(archive),
        "updated_sha256": digest(manuscript), "tables_source": str(args.results / "paper_tables"),
        "empirical_claims_policy": "generated tables; original unverified performance assertions removed"})


if __name__ == "__main__":
    main()

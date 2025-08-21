# Anonymous FairDefer supplementary material

Read supplement.pdf first. This is additional technical detail and supporting
data, not an extended replacement main paper or a new experimental study.

The data/ CSVs contain the complete included trial results, metric summaries,
paired comparisons, five unavailable ablation records, calibration/EO records,
capacities, solver/slack evidence and descriptive simulated-expert statistics.
Source-path columns were removed from these submission copies only. Values and
missingness are unchanged; originals remain sealed. Blank cells denote unavailable
values, not zero. CSV fractions are not percentages unless explicitly stated.
Main policies labelled OvA in data are called OvA-Greedy in the main paper.

configuration.json omits data/output filesystem locations and the unexecuted
Pareto grid; environment.json omits host/platform metadata. Both contain only
allowlisted scientific settings. No repository, model, raw log, private source
snapshot, full study manifest, applicant-level dataset or user identifier is
included. This package does not itself supply a standalone training pipeline.

The PDF can be rebuilt with a standard LaTeX installation:
  latexmk -pdf supplement.tex
or with Tectonic and its normal package resources:
  tectonic supplement.tex
No experiment runs during this build. Tables are already generated from the
retained CSVs; all numeric values can be inspected directly in those files.

Included phases: main, ablations (including failures), group sensitivity,
capacity sensitivity, scalability, EO reliability, available calibration and
solver/slack audits. The full Pareto sweep was omitted before evaluation and
is not represented by partial results or a replacement sweep.

AI assistance and known/missing version/prompt information are disclosed in
Section 11 and ai_prompt_excerpts.txt. No AI-generated raster image is included.

CONTENTS_SHA256.json enumerates the explicit file allowlist with checksums.
This is a packaging checksum list, not the private scientific provenance manifest.

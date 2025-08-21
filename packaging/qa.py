"""Packaging-only QA. Reads frozen evidence; never runs experiments or changes seals."""
from pathlib import Path
from datetime import datetime, timezone
import csv
import hashlib
import json
import re
import sys
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
from submission_consistency import check

OUT = ROOT / "results/baf_corrected"
AUDIT = OUT / "audit/packaging"
EXPECTED = "2b60245a3b1f1737822f8a51292af329785a92f0abed9bb4c564fa95751e7154"
RENAMES = {"pfrommer2024workload": "alves2024costsensitive",
           "zhao2025noneed": "bary2025noneed",
           "uncertaintyaware2024collab": "pearson2026uncertainty"}


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def uncomment(text):
    return "\n".join(re.split(r"(?<!\\)%", line)[0] for line in text.splitlines())


def normalize_body(text):
    text = uncomment(text)
    for before, after in RENAMES.items():
        text = text.replace(before, after)
    return re.sub(r"\s+", " ", text).strip()


def inputs(path, seen=None):
    seen = set() if seen is None else seen
    path = Path(path).resolve()
    if path in seen:
        return {}
    seen.add(path)
    text = path.read_text()
    result = {str(path.relative_to(ROOT)): text}
    for name in re.findall(r"\\input\{([^}]+)\}", uncomment(text)):
        child = ROOT / name
        if not child.suffix:
            child = child.with_suffix(".tex")
        result.update(inputs(child, seen))
    return result


def bibliography(text):
    entries = {}
    for kind, key, body in re.findall(r"^@(\w+)\{([^,]+),\s*\n(.*?)^\}", text, re.M | re.S):
        if key in entries:
            raise ValueError("Duplicate bibliography key: " + key)
        fields = {}
        for line in body.splitlines():
            match = re.match(r"\s*(\w+)\s*=\s*(.*?)(?:,)?\s*$", line)
            if match:
                value = match[2].rstrip(",").strip()
                fields[match[1].lower()] = value[1:-1] if value.startswith("{") and value.endswith("}") else value
        entries[key] = dict(kind=kind.lower(), **fields)
    return entries


def main():
    AUDIT.mkdir(parents=True, exist_ok=True)
    stamp = datetime.now(timezone.utc).isoformat()
    paper = ROOT / "Fairdefer-manuscript.tex"
    sources = inputs(paper)
    expanded = "\n".join(uncomment(v) for v in sources.values())
    keys = sorted({key.strip() for group in re.findall(r"\\cite\w*\{([^}]+)\}", expanded)
                   for key in group.split(",")})
    bib = bibliography((ROOT / "ijcai19.bib").read_text())
    reverse = {v: k for k, v in RENAMES.items()}
    citation_rows = []
    citation_issues = []
    metadata_warnings = []
    for key in keys:
        entry = bib.get(key, {})
        required = ["author", "title", "year", "url"]
        if entry.get("kind") == "inproceedings":
            required.append("booktitle")
        if entry.get("kind") == "article":
            required.append("journal")
        if entry.get("kind") == "misc":
            required.append("howpublished")
        missing = [f for f in required if not entry.get(f)]
        note = "Core metadata verified against primary publisher/author sources."
        if key in {"madras2018predict", "hardt2016equality", "ke2017lightgbm"}:
            note += " Publisher BibTeX leaves pages empty; no pages/DOI guessed."
            metadata_warnings.append(key + ": publisher page range unavailable")
        if key in reverse:
            note += " Corrected misleading legacy identifier " + reverse[key] + "."
        if key == "pearson2026uncertainty":
            note += " March 2026 TMLR article, not the separate 2024 thesis; author institution and publisher search record agree."
        if entry.get("kind") == "misc":
            note += " Cited as identified arXiv preprint; no unverified journal/volume/pages asserted."
        if key == "perron2023ortool":
            note += " Uses the official 2023 CP-SAT-LP solver reference, not an invented software-paper title."
        if missing:
            citation_issues.append(key + ": missing " + ", ".join(missing))
        citation_rows.append({"Citation key": key, "Original key": reverse.get(key, key),
            "Used in manuscript": "Yes", "Found in .bib": "Yes" if entry else "No",
            "Metadata complete?": "Core yes; see notes" if not missing else "No",
            "Authors": entry.get("author", ""), "Title": entry.get("title", ""),
            "Year": entry.get("year", ""), "Venue": entry.get("booktitle", entry.get("journal", entry.get("howpublished", ""))),
            "Volume": entry.get("volume", "N/A or not supplied"),
            "Issue": entry.get("number", "N/A or not supplied"),
            "Pages/article": entry.get("pages", "N/A or not supplied"),
            "DOI": entry.get("doi", "Not asserted"), "Source": entry.get("url", ""), "Notes": note})
    with (AUDIT / "citation_audit.csv").open("w", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=list(citation_rows[0]))
        writer.writeheader()
        writer.writerows(citation_rows)
    md = ["# Citation audit", "", f"Generated {stamp}. Reconstructed bibliography; the original .bib was not recovered.", "",
          "All cited entries have identifiable primary sources. Compatibility keys were corrected for three misleading names/years. "
          "Core completeness does not imply that absent page ranges, issue numbers or DOI values were invented. "
          "The CSV retains every author/title/year/venue/volume/page/identifier field. Bibliography rendering remains untested until the style dependency is supplied.", "",
          "| Citation key | Used in manuscript | Found in .bib | Metadata complete? | Source / notes |",
          "|---|---|---|---|---|"]
    for row in citation_rows:
        md.append(f"| {row['Citation key']} | Yes | {row['Found in .bib']} | {row['Metadata complete?']} | [Primary record]({row['Source']}). {row['Notes']} |")
    md += ["", "## Metadata cross-checks", "",
           "- Uncertainty-aware article: [author institution](https://researchportal.ulisboa.pt/en/publications/uncertainty-aware-systems-for-human-ai-collaboration/) and [authors' publication page](https://research.feedzai.com/publication/uncertainty-aware-systems-for-human-ai-collaboration/). The OpenReview PDF fetch encountered a browser challenge; no challenge was bypassed.",
           "- CP-SAT: [Google citation guidance](https://developers.google.com/optimization/support/cite) and the linked Dagstuhl publisher record.",
           "- Optuna: [authors' recommended citation](https://github.com/optuna/optuna#reference).",
           "- Madras, Hardt and LightGBM: publisher-supplied BibTeX has empty page fields. These remain omitted; optional pagination needs manual verification if required by the venue.",
           "- Keswani: the cited source is the 2022 arXiv paper, not the different 2023 closed-loop article.",
           "- Bary: 2025 is the first arXiv publication year; the current record includes a 2026 revision. No peer-reviewed venue is asserted."]
    (OUT / "audit/citation_audit.md").write_text("\n".join(md) + "\n")

    consistency = check(Path("results/baf_corrected"), Path("Fairdefer-manuscript.tex"))
    (AUDIT / "consistency.json").write_text(json.dumps(consistency, indent=2) + "\n")
    test_xml = AUDIT / "tests.xml"
    suites = list(ET.parse(test_xml).getroot().iter("testsuite")) if test_xml.exists() else []
    counts = {k: sum(int(s.get(k, 0)) for s in suites) for k in ("tests", "failures", "errors", "skipped")}
    counts["passed"] = counts["tests"] - sum(counts[k] for k in ("failures", "errors", "skipped"))
    source_ids = []
    for name, text in sources.items():
        for n, line in enumerate(text.splitlines(), 1):
            if re.search(r"Warwick|Mahender|Ruby Rani|Epiphaniou|Carsten Maple|kumar2_m|/mnt/|/home/|@Warwick", line, re.I):
                source_ids.append({"file": name, "line": n})
    manifest_hash = digest(OUT / "submission_evidence_manifest.json")
    source_model = json.loads((OUT / "manifest.json").read_text())["source_sha256"]
    frozen_source_issues = [p for p, value in source_model.items() if digest(ROOT / p) != value]
    body_unchanged = normalize_body(paper.read_text()) == normalize_body((ROOT / "docs/submission_manuscript_plan.tex").read_text())
    issues = citation_issues + consistency["issues"] + frozen_source_issues
    if manifest_hash != EXPECTED:
        issues.append("Submission manifest changed")
    if not body_unchanged:
        issues.append("Non-citation/non-comment manuscript body changed")
    if not counts["tests"] or counts["failures"] or counts["errors"] or counts["skipped"]:
        issues.append("Full tests not all passing")
    if test_xml.exists() and test_xml.stat().st_mtime < max(paper.stat().st_mtime, (ROOT / "ijcai19.bib").stat().st_mtime):
        issues.append("Tests predate packaging edits")
    figures = re.findall(r"\\includegraphics(?:\[[^]]*\])?\{([^}]+)\}", expanded)
    pareto_figures = [p for p in figures if "pareto" in p.lower() or "fig2" in p.lower()]
    if pareto_figures:
        issues.append("Excluded Pareto figure included")
    record = {"created_utc": stamp, "scope": "packaging_only", "issues": issues,
        "manifest_sha256": manifest_hash, "frozen_source_files_verified": len(source_model),
        "manuscript_body_unchanged_except_citation_keys_and_comments": body_unchanged,
        "citation_count": len(keys), "bibliography_entries": len(bib), "missing_citations": citation_issues,
        "metadata_warnings": metadata_warnings, "tests": counts,
        "anonymity": {"source_identity_matches": source_ids, "pdf_checked": False, "venue_policy_confirmed": False},
        "figures": figures, "pareto_figure_references": pareto_figures,
        "tables_source_count": len([n for n in sources if "/tables/" in n]),
        "compiled": False, "build_blocker": "Missing ijcai19.sty; no PDF produced",
        "venue_confirmed": False, "page_counts": None,
        "recommendation": "NOT READY — BLOCKING ISSUES REMAIN",
        "sha256": {str(p.relative_to(ROOT)): digest(p) for p in
                   [paper, ROOT / "ijcai19.bib", ROOT / "named.bst", test_xml, AUDIT / "consistency.json"]}}
    (AUDIT / "qa.json").write_text(json.dumps(record, indent=2) + "\n")
    print(json.dumps(record, indent=2))
    raise SystemExit(bool(issues))


if __name__ == "__main__":
    main()

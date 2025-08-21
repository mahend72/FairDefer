"""Acquire original BAF Base, fingerprint it, and validate the requested split."""
import argparse
from pathlib import Path
import shutil
import urllib.request
import zipfile

import yaml
from fairdefer.data import load_baf, temporal_split, ProtocolError, validate_baf_protocol
from fairdefer.utils import digest, json_write

URL = "https://www.kaggle.com/api/v1/datasets/download/sgpjesus/bank-account-fraud-dataset-neurips-2022/Base.csv?datasetVersionNumber=2"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="configs/manuscript.yaml")
    parser.add_argument("--download", action="store_true")
    parser.add_argument("--archive", type=Path)
    args = parser.parse_args()
    cfg = yaml.safe_load(Path(args.config).read_text())
    target = Path(cfg["data"])
    target.parent.mkdir(parents=True, exist_ok=True)
    archive = args.archive
    if args.download and not target.exists():
        archive = target.parent / "Base.csv.zip"
        urllib.request.urlretrieve(URL, archive)
    if archive and not target.exists():
        with zipfile.ZipFile(archive) as z, z.open("Base.csv") as source, target.open("wb") as dest:
            shutil.copyfileobj(source, dest)
    if not target.exists():
        raise SystemExit(f"Missing {target}. Use --download or obtain Base.csv from the official Kaggle dataset.")
    df = load_baf(target)
    audit = {"source_url": URL, "sha256": digest(target), "rows": len(df),
             "months": {int(k): int(v) for k, v in df.month.value_counts().sort_index().items()},
             "protocol": cfg["protocol"], "config": cfg["splits"]}
    try:
        if cfg.get("dataset_kind") == "baf":
            validate_baf_protocol(df, cfg["splits"])
        parts = temporal_split(df, cfg["splits"])
        audit["split_valid"] = True
        audit["split_counts"] = {k: len(v.frame) for k, v in parts.items()}
        audit["split_fraud_prevalence"] = {k: float(v.y.mean()) for k, v in parts.items() if k != "test"}
        audit["test_fraud_prevalence"] = "withheld until final evaluation"
    except ProtocolError as e:
        audit.update(split_valid=False, error=str(e))
        json_write("data/processed/data_audit.json", audit)
        raise SystemExit(str(e))
    json_write("data/processed/data_audit.json", audit)
    print(audit)


if __name__ == "__main__":
    main()

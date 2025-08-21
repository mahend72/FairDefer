"""Deterministic seeds and artifact provenance."""
import hashlib
import importlib.metadata
import json
import platform
from pathlib import Path

import numpy as np


def seed_for(seed, *keys):
    text = json.dumps([int(seed), *keys], sort_keys=True)
    return int.from_bytes(hashlib.sha256(text.encode()).digest()[:4], "little") % (2**31 - 1)


def digest(path):
    with open(path, "rb") as f:
        return hashlib.file_digest(f, "sha256").hexdigest()


def json_write(path, value):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    def convert(x):
        if isinstance(x, np.generic):
            return x.item()
        if isinstance(x, np.ndarray):
            return x.tolist()
        if isinstance(x, Path):
            return str(x)
        raise TypeError(type(x).__name__)
    # Fail on NaN in manifests rather than create non-standard JSON.
    path.write_text(json.dumps(value, indent=2, default=convert, allow_nan=False) + "\n")


def environment():
    packages = ["numpy", "pandas", "scipy", "scikit-learn", "lightgbm", "optuna", "ortools", "pyarrow", "matplotlib", "joblib", "pytest"]
    return {"python": platform.python_version(), "platform": platform.platform(),
            "packages": {p: importlib.metadata.version(p) for p in packages}}

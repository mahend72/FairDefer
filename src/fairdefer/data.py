"""BAF ingestion; temporal roles are checked before any model is fitted."""
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd


class ProtocolError(ValueError):
    pass


BAF_SPLITS = {"alert": [0, 1, 2, 3], "downstream": [4, 5], "validation": [6], "test": [7]}


def validate_baf_protocol(df, spec):
    if set(df.month.unique()) != set(range(8)):
        raise ProtocolError("Public BAF must span exactly months 0–7")
    if spec != BAF_SPLITS:
        raise ProtocolError("BAF protocol must be alert 0–3 / downstream 4–5 / validation 6 / test 7")


def load_baf(path):
    path = Path(path)
    df = pd.read_parquet(path) if path.suffix == ".parquet" else pd.read_csv(path)
    df = df.drop(columns=[c for c in df if c.startswith("Unnamed:")])
    required = {"month", "fraud_bool", "customer_age"}
    if not required.issubset(df):
        raise ProtocolError(f"Missing BAF columns: {required - set(df)}")
    if not df.fraud_bool.isin([0, 1]).all() or df.month.isna().any():
        raise ProtocolError("Invalid labels or missing months")
    if not np.equal(df.month, np.floor(df.month)).all():
        raise ProtocolError("Months must be integers")
    if df.customer_age.isna().any():
        raise ProtocolError("Missing protected-group age")
    df.index = pd.Index(np.arange(len(df)), name="case_id")
    return df


@dataclass
class Partition:
    frame: pd.DataFrame
    role: str
    test_unlocked: bool = False

    def require(self, *roles):
        if self.role not in roles:
            raise ProtocolError(f"Role {self.role!r} forbidden; allowed {roles}")

    @property
    def X(self):
        return self.frame.drop(columns=["fraud_bool", "month"])

    @property
    def y(self):
        if self.role == "test" and not self.test_unlocked:
            raise ProtocolError("Test labels are locked until the entire pipeline is frozen")
        return self.frame.fraud_bool.to_numpy(dtype=np.int8)


def temporal_split(df, spec):
    roles = ["alert", "downstream", "validation", "test"]
    previous = -1
    available = set(df.month.unique())
    out = {}
    for role in roles:
        months = spec[role]
        if not months or len(set(months)) != len(months) or min(months) <= previous:
            raise ProtocolError(f"Overlapping/nonchronological months for {role}")
        if set(months) - available:
            raise ProtocolError(f"{role}: missing months {sorted(set(months)-available)}; available {sorted(available)}. Do not relabel months or reuse validation as test.")
        previous = max(months)
        frame = df.loc[df.month.isin(months)].copy()
        out[role] = Partition(frame, role)
    ids = [set(v.frame.index) for v in out.values()]
    if any(ids[i] & ids[j] for i in range(4) for j in range(i)):
        raise ProtocolError("Overlapping case identifiers")
    return out


def validation_halves(part, seed):
    part.require("validation")
    # Row selection does not use labels; same holdouts for every method.
    ids = np.random.default_rng(seed).permutation(len(part.frame))
    k = len(ids) // 2
    return (Partition(part.frame.iloc[ids[:k]].copy(), "selection"),
            Partition(part.frame.iloc[ids[k:]].copy(), "calibration"))


class Encoder:
    def fit(self, part):
        part.require("alert", "downstream")
        X = part.X
        self.columns = list(X)
        self.categories = {c: sorted(X[c].dropna().astype(str).unique())
                           for c in X if not pd.api.types.is_numeric_dtype(X[c])}
        self.medians = {c: float(X[c].median()) if X[c].notna().any() else 0.0
                        for c in X if c not in self.categories}
        self.fit_ids = part.frame.index.to_numpy()
        return self

    def transform(self, X):
        if "fraud_bool" in X or "month" in X:
            raise ProtocolError("Labels/month metadata passed as model features")
        result = pd.DataFrame(index=X.index)
        for c in self.columns:
            if c in self.categories:
                values = X[c].astype(str)
                values = values.where(values.isin(self.categories[c]), other=None)
                result[c] = pd.Categorical(values, categories=self.categories[c])
            else:
                result[c] = X[c].astype(float).fillna(self.medians[c])
        return result

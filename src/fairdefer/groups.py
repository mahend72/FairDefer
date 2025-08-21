"""Groups depend only on features and a fixed, documented rule."""
import numpy as np
from .experts import uniform_by_id


def protected_groups(X, kind="age", cutoff=50, seed=0):
    if kind == "age":
        return (X.customer_age.to_numpy() >= cutoff).astype(int)
    if kind == "synthetic":
        # Imbalanced stress group, enriched among older/low-income applicants.
        probability = (0.03 + 0.20 * (X.customer_age.to_numpy() >= cutoff)
                       + 0.08 * (X.income.to_numpy() < 0.3))
        return (uniform_by_id(X.index.to_numpy(), seed, 0) < probability).astype(int)
    raise ValueError(f"Unknown grouping {kind}")

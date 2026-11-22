"""Paired (common-random-number) conditional-on-label decision bootstrap primitives.

Labels, cases, groups and assignments are FIXED. Only the routed worker's decision is resampled:
for an observed positive, the decision is correct (D=1) with probability 1-fn; the draw is a
counter-based uniform U(case_id, worker, replicate), so the same case handled by the same worker
receives the same simulated outcome in every policy and every trial within a replicate.
Independent (unpaired) streams are obtained by passing a different `stream`.
Only observed positives matter for TPR, so negatives are never drawn.
"""
import numpy as np

_C1, _C2, _C3 = np.uint64(0x9E3779B97F4A7C15), np.uint64(0xBF58476D1CE4E5B9), np.uint64(0x94D049BB133111EB)


def _mix(x):
    """splitmix64 finalizer on uint64 arrays (wraparound arithmetic intended)."""
    with np.errstate(over="ignore"):
        x = np.asarray(x, np.uint64) + _C1
        x = (x ^ (x >> np.uint64(30))) * _C2
        x = (x ^ (x >> np.uint64(27))) * _C3
        return x ^ (x >> np.uint64(31))


def uniform(seed, stream, case_id, worker, reps):
    """U[0,1) of shape (len(case_id), reps); deterministic in (seed, stream, case_id, worker, rep)."""
    case_id, worker = np.asarray(case_id, np.uint64), np.asarray(worker, np.uint64)
    h = _mix(np.uint64(seed) ^ _mix(np.uint64(stream)))
    h = _mix(h ^ case_id)
    h = _mix(h ^ (worker + np.uint64(0x1000)))
    h = _mix(h[:, None] ^ (np.arange(reps, dtype=np.uint64)[None, :] + np.uint64(0x2000)))
    return (h >> np.uint64(11)).astype(np.float64) / float(1 << 53)


def conditional_counts(fn, labels, groups, case_id, worker, seed, stream, reps):
    """Per-group (ids, P, TP) with observed positives P (broadcast) and simulated true positives TP."""
    fn, labels, groups = np.asarray(fn, float), np.asarray(labels), np.asarray(groups)
    ids = np.unique(groups)
    pos = labels == 1
    u = uniform(seed, stream, np.asarray(case_id)[pos], np.asarray(worker)[pos], reps)
    hit = (u < (1.0 - fn[pos])[:, None]).astype(np.float64)
    P = np.array([float((pos & (groups == g)).sum()) for g in ids])[:, None] * np.ones((1, reps))
    TP = np.stack([hit[groups[pos] == g].sum(axis=0) for g in ids])
    return ids, P, TP

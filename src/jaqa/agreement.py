"""Inter-annotator agreement metrics.

Implements / wraps:
  - Percent (raw) agreement + pairwise agreement matrix
  - Cohen's kappa (unweighted, linear- and quadratic-weighted)
  - Fleiss' kappa (any number of raters)
  - Krippendorff's alpha (nominal & ordinal)
  - Confusion matrices between annotators / against reference labels

Cohen's and Fleiss' kappa are implemented from first principles (and unit
tested against hand-computed values) rather than only wrapped, since this is
a data-quality *research* codebase and the metrics are the object of study.
"""

from __future__ import annotations

from itertools import combinations
from typing import Dict, List, Sequence

import numpy as np
import pandas as pd

try:
    import krippendorff as _kd
    HAS_KRIPPENDORFF = True
except Exception:  # pragma: no cover
    HAS_KRIPPENDORFF = False


# ---------------------------------------------------------------------------
# Cohen's kappa
# ---------------------------------------------------------------------------
def confusion_matrix(a: Sequence, b: Sequence, labels: Sequence) -> np.ndarray:
    """Raw confusion counts, rows = annotator A, cols = annotator B."""
    idx = {lab: i for i, lab in enumerate(labels)}
    m = np.zeros((len(labels), len(labels)), dtype=float)
    for x, y in zip(a, b):
        m[idx[x], idx[y]] += 1
    return m


def cohen_kappa(a: Sequence, b: Sequence, labels: Sequence,
                weights: str | None = None) -> float:
    """Cohen's kappa. ``weights`` in {None, 'linear', 'quadratic'}.

    kappa = 1 - sum(w * O) / sum(w * E), with O observed and E expected
    proportions and w the disagreement-weight matrix.
    """
    m = confusion_matrix(a, b, labels)
    n = m.sum()
    if n == 0:
        return float("nan")
    observed = m / n
    row = observed.sum(axis=1)
    col = observed.sum(axis=0)
    expected = np.outer(row, col)

    k = len(labels)
    i, j = np.indices((k, k))
    if weights is None:
        w = (i != j).astype(float)
    elif weights == "linear":
        w = np.abs(i - j) / (k - 1)
    elif weights == "quadratic":
        w = ((i - j) ** 2) / ((k - 1) ** 2)
    else:
        raise ValueError(f"unknown weights: {weights}")

    denom = (w * expected).sum()
    if denom == 0:
        return float("nan")
    return float(1.0 - (w * observed).sum() / denom)


def percent_agreement(a: Sequence, b: Sequence) -> float:
    a = np.asarray(a)
    b = np.asarray(b)
    return float((a == b).mean())


# ---------------------------------------------------------------------------
# Fleiss' kappa
# ---------------------------------------------------------------------------
def fleiss_kappa(ratings: np.ndarray, labels: Sequence) -> float:
    """Fleiss' kappa for ``ratings`` of shape (n_items, n_raters)."""
    ratings = np.asarray(ratings)
    n_items, n_raters = ratings.shape
    idx = {lab: i for i, lab in enumerate(labels)}
    counts = np.zeros((n_items, len(labels)), dtype=float)
    for j in range(n_raters):
        for i, v in enumerate(ratings[:, j]):
            counts[i, idx[v]] += 1

    p_j = counts.sum(axis=0) / (n_items * n_raters)            # category proportions
    P_i = ((counts ** 2).sum(axis=1) - n_raters) / (n_raters * (n_raters - 1))
    P_bar = P_i.mean()
    P_e = (p_j ** 2).sum()
    if P_e == 1.0:
        return float("nan")
    return float((P_bar - P_e) / (1 - P_e))


# ---------------------------------------------------------------------------
# Krippendorff's alpha
# ---------------------------------------------------------------------------
def krippendorff_alpha(ratings: np.ndarray, level: str = "ordinal") -> float:
    """Krippendorff's alpha; ratings shape (n_items, n_raters)."""
    if not HAS_KRIPPENDORFF:
        return float("nan")
    return float(_kd.alpha(reliability_data=np.asarray(ratings).T.astype(float),
                           level_of_measurement=level))


# ---------------------------------------------------------------------------
# Matrices over annotator sets
# ---------------------------------------------------------------------------
def pairwise_matrices(df: pd.DataFrame, annotators: List[str], suffix: str,
                      labels: Sequence, weights: str | None = None
                      ) -> Dict[str, pd.DataFrame]:
    """Pairwise agreement & kappa matrices over annotator columns
    ``{annotator}{suffix}`` (e.g. Reader1_sent)."""
    n = len(annotators)
    agree = pd.DataFrame(np.eye(n), index=annotators, columns=annotators)
    kappa = pd.DataFrame(np.eye(n), index=annotators, columns=annotators)
    for a, b in combinations(annotators, 2):
        va, vb = df[f"{a}{suffix}"], df[f"{b}{suffix}"]
        pa = percent_agreement(va, vb)
        ka = cohen_kappa(va, vb, labels, weights=weights)
        agree.loc[a, b] = agree.loc[b, a] = pa
        kappa.loc[a, b] = kappa.loc[b, a] = ka
    return {"agreement": agree, "kappa": kappa}


def interpret_kappa(k: float) -> str:
    """Landis & Koch (1977) interpretation bands."""
    if np.isnan(k):
        return "undefined"
    if k < 0:
        return "poor"
    for cut, name in [(0.20, "slight"), (0.40, "fair"), (0.60, "moderate"),
                      (0.80, "substantial")]:
        if k <= cut:
            return name
    return "almost perfect"

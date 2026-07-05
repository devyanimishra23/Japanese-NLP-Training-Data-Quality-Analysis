"""Dataset-quality checks: label-noise detection, duplicate detection,
disagreement entropy, and annotation drift.
"""

from __future__ import annotations

from typing import Dict, List, Sequence, Tuple

import numpy as np
import pandas as pd
from scipy.stats import entropy
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.neighbors import NearestNeighbors

from . import agreement, config


# ---------------------------------------------------------------------------
# Disagreement-based ambiguity / noise signals
# ---------------------------------------------------------------------------
def disagreement_entropy(df: pd.DataFrame, annotators: Sequence[str],
                         suffix: str = "_sent") -> pd.Series:
    """Shannon entropy of the label distribution across annotators per item.

    0 = full agreement; higher = more ambiguous / noisier item.
    """
    arr = df[[f"{a}{suffix}" for a in annotators]].to_numpy()
    ents = np.empty(len(arr))
    for i, row in enumerate(arr):
        _, counts = np.unique(row, return_counts=True)
        ents[i] = entropy(counts / counts.sum(), base=2)
    return pd.Series(ents, index=df.index, name="disagreement_entropy")


# ---------------------------------------------------------------------------
# Confident-learning-style label-noise detection
# ---------------------------------------------------------------------------
def detect_label_noise(texts: Sequence[str], labels: Sequence[int],
                       n_splits: int = 5, seed: int = config.RANDOM_SEED
                       ) -> Tuple[pd.DataFrame, Dict]:
    """Model-based label-noise detection (Northcutt et al., 2021 style).

    1. Out-of-fold predicted class probabilities from a char-ngram
       TF-IDF + logistic-regression model (whitespace-free Japanese friendly).
    2. Per-class self-confidence thresholds t_c = mean p(c | x labeled c).
    3. An item is flagged as *potential label noise* when its self-confidence
       falls below its class threshold AND another class exceeds its own
       threshold (off-diagonal of the confident joint).

    Returns (per-item frame with noise scores/flags, summary dict).
    """
    labels = np.asarray(labels)
    vec = TfidfVectorizer(analyzer="char_wb", ngram_range=(2, 4),
                          max_features=120_000, min_df=2, sublinear_tf=True)
    X = vec.fit_transform([str(t) for t in texts])
    clf = LogisticRegression(max_iter=2000, C=2.0, n_jobs=-1)
    cv = StratifiedKFold(n_splits=n_splits, shuffle=True, random_state=seed)
    proba = cross_val_predict(clf, X, labels, cv=cv, method="predict_proba", n_jobs=-1)
    classes = np.unique(labels)
    class_pos = {c: i for i, c in enumerate(classes)}

    self_conf = proba[np.arange(len(labels)), [class_pos[c] for c in labels]]
    thresholds = {c: self_conf[labels == c].mean() for c in classes}

    pred = classes[proba.argmax(axis=1)]
    above_other = np.zeros(len(labels), dtype=bool)
    for c in classes:
        above_other |= (pred == c) & (proba[:, class_pos[c]] >= thresholds[c]) & (labels != c)
    below_own = np.array([sc < thresholds[l] for sc, l in zip(self_conf, labels)])
    candidate = below_own & above_other  # confident-joint off-diagonal (upper bound)

    # Ordinal refinement: adjacent-class disagreements on a 5-point scale are
    # mostly legitimate subjectivity; *severe* noise is a confident prediction
    # >= 2 scale points away from the given label (e.g. polarity contradiction).
    severity = np.abs(pred.astype(int) - labels.astype(int))
    flagged = candidate & (severity >= 2)

    out = pd.DataFrame({
        "given_label": labels,
        "predicted_label": pred,
        "self_confidence": self_conf,
        "noise_score": 1.0 - self_conf,
        "noise_candidate": candidate,
        "noise_flag": flagged,
    })
    summary = {
        "n_items": int(len(labels)),
        "n_candidates_confident_joint": int(candidate.sum()),
        "candidates_pct_upper_bound": round(100 * float(candidate.mean()), 2),
        "n_flagged_severe": int(flagged.sum()),
        "flagged_severe_pct": round(100 * float(flagged.mean()), 2),
        "class_thresholds": {int(c): round(float(t), 4) for c, t in thresholds.items()},
        "mean_self_confidence": round(float(self_conf.mean()), 4),
    }
    return out, summary


# ---------------------------------------------------------------------------
# Duplicate detection
# ---------------------------------------------------------------------------
def detect_duplicates(df: pd.DataFrame, text_col: str = "norm_text",
                      near_threshold: float = 0.90,
                      max_near_pairs: int = 50_000) -> Dict:
    """Exact duplicates (after NFKC normalization + whitespace stripping) and
    near-duplicates via char 3-5 gram TF-IDF cosine similarity."""
    canon = df[text_col].astype(str).str.replace(r"\s+", "", regex=True)
    dup_mask = canon.duplicated(keep=False)
    exact_groups = (
        df.loc[dup_mask].assign(_canon=canon[dup_mask])
        .groupby("_canon").size().sort_values(ascending=False)
    )

    # Near-duplicates: 1-NN in TF-IDF space (excluding self), thresholded.
    vec = TfidfVectorizer(analyzer="char", ngram_range=(3, 5),
                          max_features=150_000, min_df=2)
    X = vec.fit_transform(canon)
    nn = NearestNeighbors(n_neighbors=2, metric="cosine", n_jobs=-1).fit(X)
    dist, idx = nn.kneighbors(X)
    sim = 1.0 - dist[:, 1]
    partner = idx[:, 1]
    near_mask = (sim >= near_threshold) & ~dup_mask.to_numpy()

    pairs = set()
    order = np.argsort(-sim)
    for i in order:
        if not near_mask[i]:
            continue
        a, b = sorted((int(i), int(partner[i])))
        pairs.add((a, b))
        if len(pairs) >= max_near_pairs:
            break

    return {
        "n_rows": int(len(df)),
        "exact_duplicate_rows": int(dup_mask.sum()),
        "exact_duplicate_groups": int(len(exact_groups)),
        "largest_duplicate_group": int(exact_groups.iloc[0]) if len(exact_groups) else 0,
        "near_duplicate_pairs": int(len(pairs)),
        "near_threshold": near_threshold,
        "near_similarity_scores": sim,
        "exact_dup_mask": dup_mask,
        "near_pairs": sorted(pairs),
    }


def duplicate_label_conflicts(df: pd.DataFrame, dup_info: Dict,
                              label_col: str = "reader_majority_sent",
                              text_col: str = "norm_text") -> Dict:
    """Among exact-duplicate texts, how often do the labels disagree?
    Duplicates with conflicting labels are direct evidence of annotation noise."""
    mask = dup_info["exact_dup_mask"]
    sub = df.loc[mask].copy()
    sub["_canon"] = sub[text_col].astype(str).str.replace(r"\s+", "", regex=True)
    conflicts = 0
    groups = 0
    for _, g in sub.groupby("_canon"):
        groups += 1
        if g[label_col].nunique() > 1:
            conflicts += 1
    return {
        "duplicate_groups": int(groups),
        "groups_with_conflicting_labels": int(conflicts),
        "conflict_rate_pct": round(100 * conflicts / groups, 2) if groups else 0.0,
    }


# ---------------------------------------------------------------------------
# Annotation drift
# ---------------------------------------------------------------------------
def drift_over_time(df: pd.DataFrame, annotators: List[str],
                    suffix: str = "_sent", freq: str = "year") -> pd.DataFrame:
    """Per-period Fleiss' kappa, mean pairwise Cohen's kappa, raw agreement,
    and label distribution — to detect annotation drift across collection time."""
    rows = []
    for period, g in df.groupby(freq):
        if len(g) < 50:
            continue
        arr = g[[f"{a}{suffix}" for a in annotators]].to_numpy()
        fk = agreement.fleiss_kappa(arr, config.SENTIMENT_CLASSES)
        mats = agreement.pairwise_matrices(g, annotators, suffix, config.SENTIMENT_CLASSES)
        k = mats["kappa"].to_numpy()
        pa = mats["agreement"].to_numpy()
        triu = np.triu_indices_from(k, 1)
        rows.append({
            "period": period,
            "n_items": len(g),
            "fleiss_kappa": fk,
            "mean_pairwise_kappa": float(k[triu].mean()),
            "raw_agreement": float(pa[triu].mean()),
            "full_agreement_rate": float(g["reader_full_agreement"].mean()),
            "mean_reader_sent": float(g[[f"{a}{suffix}" for a in annotators]].mean().mean()),
            "neutral_rate": float((g["reader_majority_sent"] == 0).mean()),
        })
    return pd.DataFrame(rows).sort_values("period").reset_index(drop=True)

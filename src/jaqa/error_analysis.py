"""Annotation error / disagreement taxonomy.

Every item where the three readers do not fully agree is assigned to one or
more categories of a linguistically motivated error taxonomy. Categories are
ordered from most to least severe; ``primary_category`` reports the most
severe applicable one.

Taxonomy
--------
POLARITY_FLIP        readers disagree on the *sign* of sentiment (pos vs neg)
NEUTRAL_BOUNDARY     disagreement involves neutral vs a polar class
INTENSITY_ONLY       same polarity, different strength (e.g. +1 vs +2)
WRITER_READER_GAP    readers agree with each other but differ from the writer
                     by >= 2 scale points (private state not recoverable)
Modifier flags (language/culture-specific ambiguity sources):
SHORT_TEXT           <= 5 morphological tokens
EMOJI_KAOMOJI        post contains emoji or kaomoji
IRONY_ELLIPSIS       contains ellipsis (…) — frequent marker of understatement
QUESTION_FORM        interrogative post
"""

from __future__ import annotations

from typing import Dict, List

import numpy as np
import pandas as pd

from . import config

SEVERITY_ORDER = ["POLARITY_FLIP", "NEUTRAL_BOUNDARY", "INTENSITY_ONLY"]


def categorize_disagreements(df: pd.DataFrame) -> pd.DataFrame:
    """Assign disagreement categories. Requires text features
    (has_emoji/has_kaomoji/has_ellipsis/has_question, n_tokens) and
    reader sentiment columns."""
    sent_cols = [f"{a}_sent" for a in config.ANNOTATORS]
    arr = df[sent_cols].to_numpy()
    signs = np.sign(arr)

    disagree = ~(arr == arr[:, [0]]).all(axis=1)
    has_pos = (signs > 0).any(axis=1)
    has_neg = (signs < 0).any(axis=1)
    has_neu = (signs == 0).any(axis=1)

    polarity_flip = disagree & has_pos & has_neg
    neutral_boundary = disagree & ~polarity_flip & has_neu & (has_pos | has_neg)
    intensity_only = disagree & ~polarity_flip & ~neutral_boundary

    writer_gap = (df[f"{config.WRITER}_sent"] - df["AvgReaders_sent"]).abs() >= 2

    out = df.copy()
    out["cat_polarity_flip"] = polarity_flip
    out["cat_neutral_boundary"] = neutral_boundary
    out["cat_intensity_only"] = intensity_only
    out["cat_writer_reader_gap"] = writer_gap
    out["mod_short_text"] = out["n_tokens"] <= 5
    out["mod_emoji_kaomoji"] = out["has_emoji"] | out["has_kaomoji"]
    out["mod_irony_ellipsis"] = out["has_ellipsis"]
    out["mod_question_form"] = out["has_question"]

    def _primary(row) -> str:
        for cat in SEVERITY_ORDER:
            if row[f"cat_{cat.lower()}"]:
                return cat
        return "FULL_AGREEMENT"

    out["primary_category"] = out.apply(_primary, axis=1)
    return out


def error_category_summary(df: pd.DataFrame) -> pd.DataFrame:
    """Counts and rates per category, plus ambiguity-modifier enrichment:
    how much more frequent each modifier is among disagreements vs agreements."""
    n = len(df)
    disagree = df["primary_category"] != "FULL_AGREEMENT"
    rows: List[Dict] = []
    for cat in SEVERITY_ORDER:
        m = df[f"cat_{cat.lower()}"]
        rows.append({"category": cat, "type": "disagreement",
                     "count": int(m.sum()), "pct_of_corpus": round(100 * m.mean(), 2)})
    rows.append({"category": "WRITER_READER_GAP", "type": "subjective-objective",
                 "count": int(df["cat_writer_reader_gap"].sum()),
                 "pct_of_corpus": round(100 * df["cat_writer_reader_gap"].mean(), 2)})
    for mod in ["short_text", "emoji_kaomoji", "irony_ellipsis", "question_form"]:
        m = df[f"mod_{mod}"]
        rate_dis = m[disagree].mean()
        rate_agr = m[~disagree].mean()
        rows.append({
            "category": mod.upper(), "type": "ambiguity modifier",
            "count": int(m.sum()), "pct_of_corpus": round(100 * m.mean(), 2),
            "rate_in_disagreements_pct": round(100 * float(rate_dis), 2),
            "rate_in_agreements_pct": round(100 * float(rate_agr), 2),
            "enrichment": round(float(rate_dis / rate_agr), 2) if rate_agr > 0 else np.nan,
        })
    return pd.DataFrame(rows)


def sample_error_examples(df: pd.DataFrame, category: str, k: int = 5,
                          seed: int = config.RANDOM_SEED) -> pd.DataFrame:
    """Representative examples of a disagreement category for the report."""
    cols = ["text", f"{config.WRITER}_sent"] + [f"{a}_sent" for a in config.ANNOTATORS]
    sub = df[df["primary_category"] == category]
    if len(sub) == 0:
        return pd.DataFrame(columns=cols)
    return sub.sample(min(k, len(sub)), random_state=seed)[cols]

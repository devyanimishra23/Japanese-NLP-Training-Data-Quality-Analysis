"""Loading and tidying WRIME v2, plus the missing-label audit."""

from __future__ import annotations

import json
from typing import Dict

import numpy as np
import pandas as pd

from . import config


def load_wrime(path=None) -> pd.DataFrame:
    """Load WRIME v2 and tidy the schema.

    Returns a DataFrame with:
      - ``text``          raw post text
      - ``user_id``       writer id (60 writers)
      - ``datetime``      post timestamp (2015-2020)
      - ``split``         train / dev / test
      - ``{Ann}_sent``    sentiment in {-2..2} for Writer, Reader1..3, AvgReaders
      - ``{Ann}_{Emo}``   emotion intensity in {0..3}
    """
    path = path or config.WRIME_PATH
    df = pd.read_csv(path, sep="\t")

    rename = {
        "Sentence": "text",
        "UserID": "user_id",
        "Datetime": "datetime",
        "Train/Dev/Test": "split",
    }
    for ann in [config.WRITER, *config.ANNOTATORS]:
        rename[f"{ann}_Sentiment"] = f"{ann}_sent"
    rename["Avg. Readers_Sentiment"] = "AvgReaders_sent"
    for emo in config.EMOTIONS:
        rename[f"Avg. Readers_{emo}"] = f"AvgReaders_{emo}"
    df = df.rename(columns=rename)

    df["datetime"] = pd.to_datetime(df["datetime"], format="%Y/%m/%d %H:%M", errors="coerce")
    df["year"] = df["datetime"].dt.year
    df["quarter"] = df["datetime"].dt.to_period("Q").astype(str)

    # Reader majority sentiment (ties -> rounded mean, a standard ordinal fallback)
    sent_cols = [f"{a}_sent" for a in config.ANNOTATORS]
    arr = df[sent_cols].to_numpy()

    def _majority(row: np.ndarray) -> int:
        vals, counts = np.unique(row, return_counts=True)
        if counts.max() >= 2:
            return int(vals[counts.argmax()])
        return int(np.clip(np.rint(row.mean()), -2, 2))

    df["reader_majority_sent"] = np.apply_along_axis(_majority, 1, arr)
    df["reader_full_agreement"] = (arr == arr[:, [0]]).all(axis=1)
    df["reader_range"] = arr.max(axis=1) - arr.min(axis=1)
    return df


def missing_label_audit(df: pd.DataFrame) -> Dict:
    """Audit missing / out-of-range labels for every annotator column."""
    report: Dict[str, Dict] = {"n_rows": int(len(df)), "columns": {}}
    for ann in [config.WRITER, *config.ANNOTATORS]:
        col = f"{ann}_sent"
        vals = df[col]
        report["columns"][col] = {
            "missing": int(vals.isna().sum()),
            "out_of_range": int((~vals.isin(config.SENTIMENT_CLASSES)).sum()),
        }
        for emo in config.EMOTIONS:
            col = f"{ann}_{emo}"
            vals = df[col]
            report["columns"][col] = {
                "missing": int(vals.isna().sum()),
                "out_of_range": int((~vals.isin(config.INTENSITY_CLASSES)).sum()),
            }
    report["missing_text"] = int(df["text"].isna().sum() + (df["text"].astype(str).str.strip() == "").sum())
    report["missing_datetime"] = int(df["datetime"].isna().sum())
    report["total_missing_labels"] = int(sum(c["missing"] for c in report["columns"].values()))
    report["total_out_of_range"] = int(sum(c["out_of_range"] for c in report["columns"].values()))
    return report


def save_json(obj: Dict, name: str) -> None:
    out = config.RESULTS / name
    with open(out, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2, default=str)

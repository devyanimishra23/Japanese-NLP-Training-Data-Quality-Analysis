"""Publication-quality figures (300 dpi PNG into ``figures/``)."""

from __future__ import annotations

from typing import Dict, List

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from . import config
from .config import PALETTE

config.set_plot_style()


def _save(fig, name: str) -> None:
    fig.savefig(config.FIGURES / name)
    plt.close(fig)
    print(f"  [fig] figures/{name}")


# ---------------------------------------------------------------------------
def plot_class_distribution(df: pd.DataFrame) -> None:
    """Sentiment class distribution per annotator (writer vs 3 readers)."""
    anns = [config.WRITER, *config.ANNOTATORS]
    data = []
    for a in anns:
        vc = df[f"{a}_sent"].value_counts(normalize=True).sort_index()
        for lab, p in vc.items():
            data.append({"annotator": a, "label": int(lab), "pct": 100 * p})
    d = pd.DataFrame(data)
    fig, ax = plt.subplots(figsize=(8.2, 4.4))
    colors = [PALETTE["vermilion"], PALETTE["ink"], PALETTE["teal"], PALETTE["gold"]]
    sns.barplot(d, x="label", y="pct", hue="annotator", palette=colors, ax=ax)
    ax.set_xlabel("Sentiment class (−2 = strong negative … +2 = strong positive)")
    ax.set_ylabel("% of posts")
    ax.set_title("Class distribution by annotator — writers report far more emotion than readers perceive")
    ax.legend(title=None, ncols=4, loc="upper right")
    _save(fig, "class_distribution.png")


def plot_emotion_distribution(df: pd.DataFrame) -> None:
    """Emotion 'present' rate (intensity >= 2): writer vs readers-average."""
    rows = []
    for emo in config.EMOTIONS:
        rows.append({"emotion": emo, "annotator": "Writer (subjective)",
                     "pct": 100 * (df[f"Writer_{emo}"] >= config.INTENSITY_PRESENT_THRESHOLD).mean()})
        reader_present = sum(
            (df[f"{a}_{emo}"] >= config.INTENSITY_PRESENT_THRESHOLD).mean() for a in config.ANNOTATORS
        ) / 3
        rows.append({"emotion": emo, "annotator": "Readers (objective, avg)",
                     "pct": 100 * reader_present})
    d = pd.DataFrame(rows)
    fig, ax = plt.subplots(figsize=(8.2, 4.2))
    sns.barplot(d, x="emotion", y="pct", hue="annotator",
                palette=[PALETTE["vermilion"], PALETTE["ink"]], ax=ax)
    ax.set_ylabel("% posts with intensity ≥ 2")
    ax.set_xlabel("")
    ax.set_title("Writer-reported vs reader-perceived emotions — the subjectivity gap")
    ax.legend(title=None)
    _save(fig, "emotion_distribution.png")


def plot_agreement_heatmaps(agree: pd.DataFrame, kappa: pd.DataFrame,
                            kappa_w: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 3, figsize=(13.5, 3.9))
    for ax, mat, title, cmap in [
        (axes[0], agree, "Raw % agreement", "Blues"),
        (axes[1], kappa, "Cohen's κ (unweighted)", "Purples"),
        (axes[2], kappa_w, "Cohen's κ (quadratic-weighted)", "Greens"),
    ]:
        sns.heatmap(mat, annot=True, fmt=".2f", vmin=0, vmax=1, cmap=cmap,
                    cbar=False, square=True, ax=ax,
                    annot_kws={"fontsize": 11, "fontweight": "bold"})
        ax.set_title(title)
        ax.grid(False)
    fig.suptitle("Pairwise inter-annotator agreement — sentiment (5-class)",
                 fontweight="bold", y=1.04)
    _save(fig, "kappa_heatmap.png")


def plot_confusion(cm: np.ndarray, xlab: str, ylab: str, title: str,
                   fname: str, normalize: str = "true") -> None:
    m = cm.astype(float)
    if normalize == "true":
        m = m / m.sum(axis=1, keepdims=True).clip(min=1)
    labels = [config.SENTIMENT_NAMES[c] for c in config.SENTIMENT_CLASSES]
    fig, ax = plt.subplots(figsize=(5.6, 4.8))
    sns.heatmap(m, annot=True, fmt=".2f", cmap="rocket_r", vmin=0, vmax=1,
                xticklabels=labels, yticklabels=labels, ax=ax, square=True,
                cbar_kws={"label": "row-normalized proportion"})
    ax.set_xlabel(xlab)
    ax.set_ylabel(ylab)
    ax.set_title(title)
    ax.grid(False)
    plt.setp(ax.get_xticklabels(), rotation=30, ha="right")
    _save(fig, fname)


def plot_fleiss_per_emotion(fleiss_emotions: Dict[str, Dict[str, float]]) -> None:
    d = pd.DataFrame(fleiss_emotions).T.reset_index().rename(columns={"index": "emotion"})
    d = d.sort_values("binary_presence", ascending=True)
    fig, ax = plt.subplots(figsize=(7.8, 4.6))
    y = np.arange(len(d))
    ax.barh(y + 0.19, d["intensity_4class"], height=0.36,
            color=PALETTE["grey"], label="Fleiss' κ — 4-level intensity")
    ax.barh(y - 0.19, d["binary_presence"], height=0.36,
            color=PALETTE["ink"], label="Fleiss' κ — binary presence (≥2)")
    ax.set_yticks(y, d["emotion"])
    ax.axvline(0.4, color=PALETTE["vermilion"], ls="--", lw=1.2)
    ax.text(0.405, len(d) - 0.4, "fair/moderate\nboundary (0.40)",
            color=PALETTE["vermilion"], fontsize=9, va="top")
    ax.set_xlabel("Fleiss' κ across 3 readers")
    ax.set_title("Per-emotion inter-annotator agreement")
    ax.legend(loc="lower right")
    _save(fig, "fleiss_per_emotion.png")


def plot_drift(drift: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2))
    ax = axes[0]
    ax.plot(drift["period"], drift["fleiss_kappa"], "o-", color=PALETTE["ink"],
            lw=2, label="Fleiss' κ")
    ax.plot(drift["period"], drift["mean_pairwise_kappa"], "s--",
            color=PALETTE["teal"], lw=1.6, label="mean pairwise Cohen's κ")
    ax.plot(drift["period"], drift["full_agreement_rate"], "^:",
            color=PALETTE["grey"], lw=1.6, label="full 3-way agreement rate")
    ax.set_title("Reader agreement over collection time")
    ax.set_xlabel("Year")
    ax.set_ylabel("Agreement")
    ax.legend(fontsize=9)

    ax = axes[1]
    ax.plot(drift["period"], drift["neutral_rate"], "o-",
            color=PALETTE["vermilion"], lw=2, label="neutral-label rate")
    ax.plot(drift["period"], drift["mean_reader_sent"], "s--",
            color=PALETTE["gold"], lw=1.8, label="mean reader sentiment")
    ax.axhline(0, color="#999", lw=0.8)
    ax.set_title("Label distribution drift")
    ax.set_xlabel("Year")
    ax.legend(fontsize=9)
    fig.suptitle("Annotation drift, 2015–2020", fontweight="bold", y=1.03)
    _save(fig, "drift_over_time.png")


def plot_char_types(dist: pd.Series) -> None:
    d = dist.head(10)[::-1] * 100
    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    colors = [PALETTE["ink"]] * len(d)
    ax.barh(d.index, d.values, color=colors)
    for i, v in enumerate(d.values):
        ax.text(v + 0.3, i, f"{v:.1f}%", va="center", fontsize=9)
    ax.set_xlabel("% of all characters in corpus")
    ax.set_title("Character-type distribution — the orthographic mix of Japanese SNS text")
    _save(fig, "char_type_distribution.png")


def plot_pos_distribution(pos: pd.Series) -> None:
    d = pos.head(10)[::-1] * 100
    fig, ax = plt.subplots(figsize=(7.4, 4.4))
    ax.barh(d.index, d.values, color=PALETTE["teal"])
    for i, v in enumerate(d.values):
        ax.text(v + 0.3, i, f"{v:.1f}%", va="center", fontsize=9)
    ax.set_xlabel("% of tokens (fugashi / UniDic)")
    ax.set_title("Part-of-speech distribution (morphological analysis)")
    _save(fig, "pos_distribution.png")


def plot_length_vs_agreement(df: pd.DataFrame) -> None:
    bins = [0, 5, 10, 20, 40, 80, 10_000]
    names = ["1–5", "6–10", "11–20", "21–40", "41–80", "80+"]
    d = df.assign(len_bin=pd.cut(df["n_tokens"], bins=bins, labels=names))
    g = d.groupby("len_bin", observed=True).agg(
        full_agree=("reader_full_agreement", "mean"),
        n=("reader_full_agreement", "size")).reset_index()
    fig, ax = plt.subplots(figsize=(7.6, 4.3))
    bars = ax.bar(g["len_bin"].astype(str), 100 * g["full_agree"], color=PALETTE["ink"])
    for b, n in zip(bars, g["n"]):
        ax.text(b.get_x() + b.get_width() / 2, b.get_height() + 0.6,
                f"n={n:,}", ha="center", fontsize= 8.5, color=PALETTE["grey"])
    ax.set_xlabel("Post length (morphological tokens)")
    ax.set_ylabel("% posts with full 3-reader agreement")
    ax.set_title("Semantic ambiguity vs text length")
    _save(fig, "length_vs_agreement.png")


def plot_noise_scores(noise_df: pd.DataFrame) -> None:
    fig, axes = plt.subplots(1, 2, figsize=(11.5, 4.2))
    ax = axes[0]
    for flag, color, lab in [(False, PALETTE["grey"], "kept"),
                             (True, PALETTE["vermilion"], "flagged as noise")]:
        sub = noise_df[noise_df["noise_flag"] == flag]
        ax.hist(sub["self_confidence"], bins=40, alpha=0.75, color=color,
                label=f"{lab} (n={len(sub):,})", density=True)
    ax.set_xlabel("Out-of-fold self-confidence  p(given label | text)")
    ax.set_ylabel("density")
    ax.set_title("Confident-learning noise detection")
    ax.legend()

    ax = axes[1]
    rate = noise_df.groupby("given_label")["noise_flag"].mean() * 100
    rate.index = [config.SENTIMENT_NAMES[c] for c in rate.index]
    ax.bar(rate.index, rate.values, color=PALETTE["ink"])
    for i, v in enumerate(rate.values):
        ax.text(i, v + 0.08, f"{v:.1f}%", ha="center", fontsize=9)
    ax.set_ylabel("% flagged as potential label noise")
    ax.set_title("Noise rate by class")
    plt.setp(ax.get_xticklabels(), rotation=25, ha="right")
    _save(fig, "noise_detection.png")


def plot_error_categories(summary: pd.DataFrame) -> None:
    cats = summary[summary["type"] == "disagreement"]
    mods = summary[summary["type"] == "ambiguity modifier"].dropna(subset=["enrichment"])
    fig, axes = plt.subplots(1, 2, figsize=(12, 4.3))
    ax = axes[0]
    order = cats.sort_values("pct_of_corpus")
    ax.barh(order["category"], order["pct_of_corpus"],
            color=[PALETTE["gold"], PALETTE["teal"], PALETTE["vermilion"]])
    for i, v in enumerate(order["pct_of_corpus"]):
        ax.text(v + 0.3, i, f"{v:.1f}%", va="center", fontsize=9)
    ax.set_xlabel("% of corpus")
    ax.set_title("Disagreement categories (3 readers)")

    ax = axes[1]
    order = mods.sort_values("enrichment")
    ax.barh(order["category"], order["enrichment"], color=PALETTE["ink"])
    ax.axvline(1.0, color=PALETTE["vermilion"], ls="--", lw=1.2)
    for i, v in enumerate(order["enrichment"]):
        ax.text(v + 0.01, i, f"×{v:.2f}", va="center", fontsize=9)
    ax.set_xlabel("Enrichment among disagreements (×, 1.0 = no effect)")
    ax.set_title("Language-specific ambiguity modifiers")
    _save(fig, "error_categories.png")


def plot_writer_reader_gap(df: pd.DataFrame) -> None:
    gap = (df["Writer_sent"] - df["AvgReaders_sent"])
    fig, ax = plt.subplots(figsize=(7.4, 4.2))
    ax.hist(gap, bins=np.arange(-4.25, 4.5, 0.5), color=PALETTE["ink"], alpha=0.9)
    ax.axvline(0, color=PALETTE["vermilion"], lw=1.4)
    ax.set_xlabel("Writer sentiment − mean reader sentiment")
    ax.set_ylabel("posts")
    m = gap.mean()
    ax.set_title(f"Subjective–objective gap (mean = {m:+.2f}): readers under-read writers' emotion")
    _save(fig, "writer_reader_gap.png")

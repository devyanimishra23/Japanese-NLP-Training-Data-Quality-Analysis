"""Central configuration: paths, dataset constants, plotting style."""

from __future__ import annotations

from pathlib import Path

import matplotlib
import matplotlib.pyplot as plt

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
ROOT = Path(__file__).resolve().parents[2]
DATA_RAW = ROOT / "data" / "raw"
DATA_PROCESSED = ROOT / "data" / "processed"
FIGURES = ROOT / "figures"
RESULTS = ROOT / "results"
DOCS = ROOT / "docs"

for _p in (DATA_RAW, DATA_PROCESSED, FIGURES, RESULTS, DOCS):
    _p.mkdir(parents=True, exist_ok=True)

WRIME_URL = "https://raw.githubusercontent.com/ids-cv/wrime/master/wrime-ver2.tsv"
WRIME_PATH = DATA_RAW / "wrime-ver2.tsv"

# ---------------------------------------------------------------------------
# Dataset constants (WRIME v2)
# ---------------------------------------------------------------------------
EMOTIONS = [
    "Joy", "Sadness", "Anticipation", "Surprise",
    "Anger", "Fear", "Disgust", "Trust",
]
ANNOTATORS = ["Reader1", "Reader2", "Reader3"]  # objective annotators
WRITER = "Writer"                               # subjective (self) annotator
SENTIMENT_CLASSES = [-2, -1, 0, 1, 2]           # strong-neg ... strong-pos
SENTIMENT_NAMES = {
    -2: "strong neg", -1: "weak neg", 0: "neutral", 1: "weak pos", 2: "strong pos",
}
INTENSITY_CLASSES = [0, 1, 2, 3]                # emotion intensity scale
INTENSITY_PRESENT_THRESHOLD = 2                 # WRIME convention: >=2 => emotion present

RANDOM_SEED = 42

# ---------------------------------------------------------------------------
# Publication-quality plotting defaults
# ---------------------------------------------------------------------------
PALETTE = {
    "ink": "#1B2A41",       # deep indigo — primary
    "vermilion": "#C1440E", # shu-iro accent
    "gold": "#C9A227",
    "teal": "#2E7F84",
    "grey": "#8A8F98",
    "paper": "#FFFFFF",
}
DIVERGING_CMAP = "RdBu_r"
SEQUENTIAL_CMAP = "viridis"


def set_plot_style() -> None:
    """Apply a consistent, publication-quality matplotlib style.

    Uses a CJK-capable font if available so Japanese text renders in figures.
    """
    cjk_candidates = [
        "Noto Sans CJK JP", "Noto Sans JP", "IPAexGothic",
        "Hiragino Sans", "Yu Gothic", "TakaoGothic",
    ]
    available = {f.name for f in matplotlib.font_manager.fontManager.ttflist}
    font_stack = [f for f in cjk_candidates if f in available] + ["DejaVu Sans"]

    plt.rcParams.update({
        "figure.dpi": 110,
        "savefig.dpi": 300,
        "savefig.bbox": "tight",
        "font.family": "sans-serif",
        "font.sans-serif": font_stack,
        "axes.unicode_minus": False,
        "font.size": 11,
        "axes.titlesize": 13,
        "axes.titleweight": "bold",
        "axes.labelsize": 11,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.25,
        "grid.linewidth": 0.6,
        "legend.frameon": False,
    })

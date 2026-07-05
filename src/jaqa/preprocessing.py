"""Unicode handling, NFKC normalization, and Japanese character-type analysis.

Japanese text mixes four scripts (kanji, hiragana, katakana, Latin) plus
full-width/half-width variants, emoji and kaomoji. These orthographic layers
are a major source of annotation ambiguity and preprocessing bugs, so we
audit them explicitly.
"""

from __future__ import annotations

import re
import unicodedata
from typing import Dict

import pandas as pd

# ---------------------------------------------------------------------------
# Character-type classification
# ---------------------------------------------------------------------------
_RANGES = {
    "hiragana": [(0x3041, 0x309F)],
    "katakana": [(0x30A0, 0x30FF), (0x31F0, 0x31FF)],
    "half_katakana": [(0xFF66, 0xFF9D)],
    "kanji": [(0x4E00, 0x9FFF), (0x3400, 0x4DBF)],
    "latin": [(0x0041, 0x005A), (0x0061, 0x007A)],
    "fullwidth_latin": [(0xFF21, 0xFF3A), (0xFF41, 0xFF5A)],
    "digit": [(0x0030, 0x0039)],
    "fullwidth_digit": [(0xFF10, 0xFF19)],
    "jp_punct": [(0x3000, 0x303F), (0xFF01, 0xFF0F), (0xFF1A, 0xFF20), (0xFF3B, 0xFF40), (0xFF5B, 0xFF65)],
    "emoji": [(0x1F300, 0x1FAFF), (0x2600, 0x27BF), (0xFE00, 0xFE0F), (0x1F000, 0x1F2FF)],
}

_KAOMOJI_RE = re.compile(r"[(（][^()（）]{1,12}[)）]")  # coarse kaomoji heuristic e.g. (^^) (´・ω・`)
_URL_RE = re.compile(r"https?://\S+")
_HASHTAG_RE = re.compile(r"[#＃]\S+")


def char_type(ch: str) -> str:
    cp = ord(ch)
    for name, ranges in _RANGES.items():
        for lo, hi in ranges:
            if lo <= cp <= hi:
                return name
    if ch.isspace():
        return "space"
    if unicodedata.category(ch).startswith("P") or unicodedata.category(ch).startswith("S"):
        return "other_punct_sym"
    return "other"


def char_type_profile(text: str) -> Dict[str, int]:
    prof: Dict[str, int] = {}
    for ch in str(text):
        t = char_type(ch)
        prof[t] = prof.get(t, 0) + 1
    return prof


def normalize_nfkc(text: str) -> str:
    """NFKC normalization: folds full-width Latin/digits, half-width katakana, etc."""
    return unicodedata.normalize("NFKC", str(text))


def normalization_audit(texts: pd.Series) -> Dict:
    """Quantify how much surface variation NFKC would remove — a proxy for
    orthographic inconsistency in the corpus."""
    changed = 0
    halfwidth_kana = 0
    fullwidth_alnum = 0
    for t in texts.astype(str):
        n = normalize_nfkc(t)
        if n != t:
            changed += 1
        if any(0xFF66 <= ord(c) <= 0xFF9D for c in t):
            halfwidth_kana += 1
        if any((0xFF21 <= ord(c) <= 0xFF5A) or (0xFF10 <= ord(c) <= 0xFF19) for c in t):
            fullwidth_alnum += 1
    n_total = len(texts)
    return {
        "n_texts": int(n_total),
        "changed_by_nfkc": int(changed),
        "changed_by_nfkc_pct": round(100 * changed / n_total, 2),
        "contains_halfwidth_katakana": int(halfwidth_kana),
        "contains_fullwidth_alnum": int(fullwidth_alnum),
    }


def add_text_features(df: pd.DataFrame) -> pd.DataFrame:
    """Attach per-post surface features used throughout the analysis."""
    texts = df["text"].astype(str)
    df = df.copy()
    df["n_chars"] = texts.str.len()
    df["has_url"] = texts.str.contains(_URL_RE)
    df["has_hashtag"] = texts.str.contains(_HASHTAG_RE)
    df["has_kaomoji"] = texts.str.contains(_KAOMOJI_RE)
    df["has_question"] = texts.str.contains(r"[?？]")
    df["has_ellipsis"] = texts.str.contains(r"(?:\.\.\.|…)")

    profiles = texts.map(char_type_profile)
    for key in ["hiragana", "katakana", "kanji", "latin", "digit", "emoji", "jp_punct"]:
        df[f"n_{key}"] = profiles.map(lambda p, k=key: p.get(k, 0))
    df["has_emoji"] = df["n_emoji"] > 0
    df["kanji_ratio"] = df["n_kanji"] / df["n_chars"].clip(lower=1)
    df["norm_text"] = texts.map(normalize_nfkc)
    return df


def corpus_char_distribution(texts: pd.Series) -> pd.Series:
    """Aggregate character-type distribution over the whole corpus."""
    total: Dict[str, int] = {}
    for t in texts.astype(str):
        for ch in t:
            k = char_type(ch)
            total[k] = total.get(k, 0) + 1
    s = pd.Series(total).sort_values(ascending=False)
    return s / s.sum()

"""Japanese tokenization & morphological analysis with fugashi (MeCab + UniDic).

Japanese is written without whitespace, so token counts, POS profiles and
lexical statistics require a morphological analyzer. We use ``fugashi``, a
Cython wrapper around MeCab, with the ``unidic-lite`` dictionary.
"""

from __future__ import annotations

from collections import Counter
from functools import lru_cache
from typing import Dict, List, Tuple

import pandas as pd

try:
    import fugashi
    _TAGGER = fugashi.Tagger()
    HAS_FUGASHI = True
except Exception:  # pragma: no cover - fallback if MeCab unavailable
    _TAGGER = None
    HAS_FUGASHI = False

# UniDic POS (pos1) -> English gloss
POS_EN = {
    "名詞": "Noun", "動詞": "Verb", "形容詞": "Adjective", "副詞": "Adverb",
    "助詞": "Particle", "助動詞": "Auxiliary", "接続詞": "Conjunction",
    "感動詞": "Interjection", "連体詞": "Adnominal", "代名詞": "Pronoun",
    "接頭辞": "Prefix", "接尾辞": "Suffix", "記号": "Symbol", "補助記号": "Aux. symbol",
    "形状詞": "Adjectival noun", "空白": "Whitespace",
}


def tokenize(text: str) -> List[str]:
    """Surface-form tokens."""
    if not HAS_FUGASHI:
        return list(str(text))
    return [w.surface for w in _TAGGER(str(text))]


def morphological_analysis(text: str) -> List[Tuple[str, str, str]]:
    """Return (surface, pos1, lemma) triples for a text."""
    if not HAS_FUGASHI:
        return [(c, "char", c) for c in str(text)]
    out = []
    for w in _TAGGER(str(text)):
        pos1 = w.feature.pos1 if w.feature.pos1 else "UNK"
        lemma = w.feature.lemma if getattr(w.feature, "lemma", None) else w.surface
        out.append((w.surface, pos1, lemma))
    return out


@lru_cache(maxsize=200_000)
def _token_count_cached(text: str) -> int:
    return len(tokenize(text))


def add_token_features(df: pd.DataFrame, text_col: str = "text") -> pd.DataFrame:
    """Attach token count and content-word count per post."""
    df = df.copy()
    n_tokens, n_content = [], []
    content_pos = {"名詞", "動詞", "形容詞", "副詞", "形状詞"}
    for t in df[text_col].astype(str):
        morphs = morphological_analysis(t)
        n_tokens.append(len(morphs))
        n_content.append(sum(1 for _, p, _ in morphs if p in content_pos))
    df["n_tokens"] = n_tokens
    df["n_content_tokens"] = n_content
    return df


def corpus_pos_distribution(texts: pd.Series, sample: int | None = None,
                            seed: int = 42) -> pd.Series:
    """POS distribution over the corpus (optionally on a random sample)."""
    if sample is not None and sample < len(texts):
        texts = texts.sample(sample, random_state=seed)
    counter: Counter = Counter()
    for t in texts.astype(str):
        for _, pos, _ in morphological_analysis(t):
            counter[POS_EN.get(pos, pos)] += 1
    s = pd.Series(counter).sort_values(ascending=False)
    return s / s.sum()


def top_lemmas_by_class(df: pd.DataFrame, label_col: str, text_col: str = "text",
                        top_k: int = 15, sample_per_class: int = 2000,
                        seed: int = 42) -> Dict[int, List[Tuple[str, int]]]:
    """Most frequent content lemmas per label class (for qualitative review)."""
    content_pos = {"名詞", "動詞", "形容詞"}
    out: Dict[int, List[Tuple[str, int]]] = {}
    for label, grp in df.groupby(label_col):
        texts = grp[text_col]
        if len(texts) > sample_per_class:
            texts = texts.sample(sample_per_class, random_state=seed)
        counter: Counter = Counter()
        for t in texts.astype(str):
            for _, pos, lemma in morphological_analysis(t):
                if pos in content_pos and len(lemma) > 1:
                    counter[lemma] += 1
        out[int(label)] = counter.most_common(top_k)
    return out

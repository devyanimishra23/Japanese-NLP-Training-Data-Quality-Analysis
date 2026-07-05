"""Stage 2 — Japanese linguistic analysis.

Morphological analysis (fugashi = MeCab + UniDic), token features,
character-type profile, POS distribution.

Outputs:
  results/linguistic_stats.json
  results/top_lemmas_by_class.json
  figures/char_type_distribution.png
  figures/pos_distribution.png
  data/processed/wrime_features.parquet  (token features added)
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from jaqa import config, data_loader, preprocessing, tokenization, visualization  # noqa: E402


def main() -> None:
    print("=== Stage 2: Linguistic analysis (fugashi/MeCab) ===")
    df = pd.read_parquet(config.DATA_PROCESSED / "wrime_features.parquet")

    print("Tokenizing 35k posts ...")
    df = tokenization.add_token_features(df)

    stats = {
        "tokenizer": "fugashi (MeCab) + unidic-lite",
        "mean_tokens_per_post": round(float(df["n_tokens"].mean()), 2),
        "median_tokens_per_post": float(df["n_tokens"].median()),
        "mean_chars_per_post": round(float(df["n_chars"].mean()), 2),
        "mean_content_tokens": round(float(df["n_content_tokens"].mean()), 2),
        "posts_with_emoji_pct": round(100 * float(df["has_emoji"].mean()), 2),
        "posts_with_kaomoji_pct": round(100 * float(df["has_kaomoji"].mean()), 2),
        "posts_with_url_pct": round(100 * float(df["has_url"].mean()), 2),
        "posts_with_hashtag_pct": round(100 * float(df["has_hashtag"].mean()), 2),
        "mean_kanji_ratio": round(float(df["kanji_ratio"].mean()), 3),
    }

    print("Character-type profile ...")
    char_dist = preprocessing.corpus_char_distribution(df["text"])
    stats["char_type_distribution"] = char_dist.round(4).to_dict()
    visualization.plot_char_types(char_dist)

    print("POS distribution (30k-post sample) ...")
    pos = tokenization.corpus_pos_distribution(df["text"], sample=30_000)
    stats["pos_distribution"] = pos.round(4).to_dict()
    visualization.plot_pos_distribution(pos)

    print("Top lemmas per sentiment class ...")
    lemmas = tokenization.top_lemmas_by_class(df, "reader_majority_sent")
    data_loader.save_json({str(k): v for k, v in lemmas.items()}, "top_lemmas_by_class.json")

    data_loader.save_json(stats, "linguistic_stats.json")
    df.to_parquet(config.DATA_PROCESSED / "wrime_features.parquet")
    print("Done.")


if __name__ == "__main__":
    main()

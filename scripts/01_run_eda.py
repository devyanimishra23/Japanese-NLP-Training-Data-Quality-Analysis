"""Stage 1 — Exploratory data analysis.

Outputs:
  results/dataset_overview.json     size, splits, users, time span
  results/missing_label_audit.json  missing / out-of-range label audit
  figures/class_distribution.png
  figures/emotion_distribution.png
  figures/writer_reader_gap.png
  data/processed/wrime_features.parquet  (text features attached)
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from jaqa import config, data_loader, preprocessing, visualization  # noqa: E402


def main() -> None:
    print("=== Stage 1: EDA ===")
    df = data_loader.load_wrime()
    print(f"Loaded {len(df):,} posts, {df['user_id'].nunique()} writers, "
          f"{df['datetime'].min():%Y-%m} → {df['datetime'].max():%Y-%m}")

    overview = {
        "n_posts": int(len(df)),
        "n_writers": int(df["user_id"].nunique()),
        "n_reader_annotators": len(config.ANNOTATORS),
        "time_span": [str(df["datetime"].min()), str(df["datetime"].max())],
        "splits": df["split"].value_counts().to_dict(),
        "sentiment_distribution_reader_majority":
            df["reader_majority_sent"].value_counts(normalize=True).sort_index()
              .round(4).to_dict(),
        "full_3reader_agreement_rate": round(float(df["reader_full_agreement"].mean()), 4),
    }
    data_loader.save_json(overview, "dataset_overview.json")

    audit = data_loader.missing_label_audit(df)
    data_loader.save_json(audit, "missing_label_audit.json")
    print(f"Missing labels: {audit['total_missing_labels']}, "
          f"out-of-range: {audit['total_out_of_range']}")

    df = preprocessing.add_text_features(df)
    norm = preprocessing.normalization_audit(df["text"])
    data_loader.save_json(norm, "normalization_audit.json")
    print(f"NFKC would alter {norm['changed_by_nfkc_pct']}% of texts")

    visualization.plot_class_distribution(df)
    visualization.plot_emotion_distribution(df)
    visualization.plot_writer_reader_gap(df)

    out = config.DATA_PROCESSED / "wrime_features.parquet"
    df.to_parquet(out)
    print(f"Saved features → {out}")


if __name__ == "__main__":
    main()

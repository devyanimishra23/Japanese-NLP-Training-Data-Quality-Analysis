"""Stage 4 — Dataset quality checks.

Label-noise detection (confident learning), disagreement entropy,
duplicate detection (exact + near), duplicate label conflicts,
annotation drift over time.

Outputs:
  results/label_noise_summary.json
  results/flagged_noise_examples.csv
  results/duplicate_report.json
  results/annotation_drift.csv
  figures/noise_detection.png
  figures/drift_over_time.png
  figures/length_vs_agreement.png
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from jaqa import config, data_loader, quality, visualization  # noqa: E402


def main() -> None:
    print("=== Stage 4: Quality checks ===")
    df = pd.read_parquet(config.DATA_PROCESSED / "wrime_features.parquet")

    # --- disagreement entropy ----------------------------------------------
    df["disagreement_entropy"] = quality.disagreement_entropy(df, config.ANNOTATORS)

    # --- label-noise detection ----------------------------------------------
    print("Confident-learning label-noise detection (5-fold OOF) ...")
    noise_df, noise_summary = quality.detect_label_noise(
        df["norm_text"], df["reader_majority_sent"])
    noise_df.index = df.index
    df["noise_score"] = noise_df["noise_score"]
    df["noise_flag"] = noise_df["noise_flag"]
    data_loader.save_json(noise_summary, "label_noise_summary.json")
    print(f"Confident-joint candidates: {noise_summary['n_candidates_confident_joint']:,} "
          f"({noise_summary['candidates_pct_upper_bound']}% upper bound); "
          f"severe label noise: {noise_summary['n_flagged_severe']:,} "
          f"({noise_summary['flagged_severe_pct']}%)")
    visualization.plot_noise_scores(noise_df)

    flagged = df[df["noise_flag"]].nlargest(200, "noise_score")[
        ["text", "reader_majority_sent", "Writer_sent", "noise_score",
         "disagreement_entropy"]]
    flagged["model_predicted"] = noise_df.loc[flagged.index, "predicted_label"]
    flagged.to_csv(config.RESULTS / "flagged_noise_examples.csv", index=False)

    # --- duplicates -----------------------------------------------------------
    print("Duplicate detection (exact + near, TF-IDF cosine) ...")
    dup = quality.detect_duplicates(df)
    conflicts = quality.duplicate_label_conflicts(df, dup)
    dup_report = {k: v for k, v in dup.items()
                  if k not in {"near_similarity_scores", "exact_dup_mask", "near_pairs"}}
    dup_report["label_conflicts_in_duplicates"] = conflicts
    example_pairs = []
    for a, b in dup["near_pairs"][:10]:
        example_pairs.append({
            "text_a": df.iloc[a]["text"], "text_b": df.iloc[b]["text"],
            "label_a": int(df.iloc[a]["reader_majority_sent"]),
            "label_b": int(df.iloc[b]["reader_majority_sent"]),
        })
    dup_report["near_duplicate_examples"] = example_pairs
    data_loader.save_json(dup_report, "duplicate_report.json")
    print(f"Exact dup rows: {dup_report['exact_duplicate_rows']}, "
          f"near-dup pairs: {dup_report['near_duplicate_pairs']}, "
          f"label-conflicting dup groups: {conflicts['groups_with_conflicting_labels']}")

    # --- drift ------------------------------------------------------------------
    print("Annotation drift over time ...")
    drift = quality.drift_over_time(df, config.ANNOTATORS)
    drift.to_csv(config.RESULTS / "annotation_drift.csv", index=False)
    visualization.plot_drift(drift)

    # --- ambiguity vs length ------------------------------------------------------
    visualization.plot_length_vs_agreement(df)

    df.to_parquet(config.DATA_PROCESSED / "wrime_features.parquet")
    print("Done.")


if __name__ == "__main__":
    main()

"""Stage 5 — Annotation error analysis.

Categorizes every reader disagreement into a linguistically motivated
taxonomy and measures how language-specific ambiguity sources (short text,
emoji/kaomoji, ellipsis, questions) enrich disagreements.

Outputs:
  results/error_category_summary.csv
  results/error_examples.json
  figures/error_categories.png
"""

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from jaqa import config, data_loader, error_analysis, visualization  # noqa: E402


def main() -> None:
    print("=== Stage 5: Error analysis ===")
    df = pd.read_parquet(config.DATA_PROCESSED / "wrime_features.parquet")

    df = error_analysis.categorize_disagreements(df)
    summary = error_analysis.error_category_summary(df)
    summary.to_csv(config.RESULTS / "error_category_summary.csv", index=False)
    print(summary.to_string(index=False))
    visualization.plot_error_categories(summary)

    examples = {}
    for cat in error_analysis.SEVERITY_ORDER:
        ex = error_analysis.sample_error_examples(df, cat, k=5)
        examples[cat] = ex.to_dict(orient="records")
    data_loader.save_json(examples, "error_examples.json")

    df.to_parquet(config.DATA_PROCESSED / "wrime_features.parquet")
    print("Done.")


if __name__ == "__main__":
    main()

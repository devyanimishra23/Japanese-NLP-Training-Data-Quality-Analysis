"""Stage 3 — Inter-annotator agreement.

Cohen's kappa (unweighted/quadratic), Fleiss' kappa, Krippendorff's alpha,
pairwise agreement matrices, confusion matrices, per-emotion agreement.

Outputs:
  results/agreement_metrics.json
  results/agreement_matrix.csv / kappa_matrix.csv / kappa_weighted_matrix.csv
  figures/kappa_heatmap.png
  figures/confusion_r1_r2.png, confusion_writer_readers.png
  figures/fleiss_per_emotion.png
"""

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from jaqa import agreement, config, data_loader, visualization  # noqa: E402


def main() -> None:
    print("=== Stage 3: Inter-annotator agreement ===")
    df = pd.read_parquet(config.DATA_PROCESSED / "wrime_features.parquet")
    readers = config.ANNOTATORS
    all_anns = [config.WRITER, *readers]
    labels = config.SENTIMENT_CLASSES

    # --- pairwise matrices (readers + writer) ------------------------------
    mats = agreement.pairwise_matrices(df, all_anns, "_sent", labels)
    mats_w = agreement.pairwise_matrices(df, all_anns, "_sent", labels, weights="quadratic")
    mats["agreement"].to_csv(config.RESULTS / "agreement_matrix.csv")
    mats["kappa"].to_csv(config.RESULTS / "kappa_matrix.csv")
    mats_w["kappa"].to_csv(config.RESULTS / "kappa_weighted_matrix.csv")
    visualization.plot_agreement_heatmaps(mats["agreement"], mats["kappa"], mats_w["kappa"])

    reader_arr = df[[f"{a}_sent" for a in readers]].to_numpy()
    triu = np.triu_indices(len(readers), 1)
    rk = agreement.pairwise_matrices(df, readers, "_sent", labels)["kappa"].to_numpy()
    rkw = agreement.pairwise_matrices(df, readers, "_sent", labels, weights="quadratic")["kappa"].to_numpy()

    metrics = {
        "sentiment_5class": {
            "mean_pairwise_cohen_kappa_readers": round(float(rk[triu].mean()), 4),
            "mean_pairwise_cohen_kappa_quadratic_readers": round(float(rkw[triu].mean()), 4),
            "fleiss_kappa_readers": round(agreement.fleiss_kappa(reader_arr, labels), 4),
            "krippendorff_alpha_ordinal_readers":
                round(agreement.krippendorff_alpha(reader_arr, "ordinal"), 4),
            "krippendorff_alpha_nominal_readers":
                round(agreement.krippendorff_alpha(reader_arr, "nominal"), 4),
            "full_3reader_agreement_rate": round(float(df["reader_full_agreement"].mean()), 4),
            "mean_writer_reader_cohen_kappa": round(float(np.mean([
                agreement.cohen_kappa(df["Writer_sent"], df[f"{r}_sent"], labels)
                for r in readers])), 4),
            "mean_writer_reader_cohen_kappa_quadratic": round(float(np.mean([
                agreement.cohen_kappa(df["Writer_sent"], df[f"{r}_sent"], labels,
                                      weights="quadratic") for r in readers])), 4),
        },
    }
    fk = metrics["sentiment_5class"]["fleiss_kappa_readers"]
    metrics["sentiment_5class"]["fleiss_interpretation"] = agreement.interpret_kappa(fk)
    print(f"Fleiss' kappa (readers, sentiment): {fk:.3f} "
          f"[{metrics['sentiment_5class']['fleiss_interpretation']}]")

    # --- confusion matrices -------------------------------------------------
    cm12 = agreement.confusion_matrix(df["Reader1_sent"], df["Reader2_sent"], labels)
    np.savetxt(config.RESULTS / "confusion_reader1_reader2.csv", cm12, fmt="%d", delimiter=",")
    visualization.plot_confusion(cm12, "Reader 2", "Reader 1",
                                 "Confusion: Reader 1 vs Reader 2 (sentiment)",
                                 "confusion_r1_r2.png")
    cmwr = agreement.confusion_matrix(df["Writer_sent"], df["reader_majority_sent"], labels)
    np.savetxt(config.RESULTS / "confusion_writer_readers.csv", cmwr, fmt="%d", delimiter=",")
    visualization.plot_confusion(cmwr, "Reader majority", "Writer (self-report)",
                                 "Confusion: writer self-label vs reader majority",
                                 "confusion_writer_readers.png")

    # --- per-emotion Fleiss kappa -------------------------------------------
    fleiss_emotions = {}
    for emo in config.EMOTIONS:
        arr = df[[f"{r}_{emo}" for r in readers]].to_numpy()
        fk4 = agreement.fleiss_kappa(arr, config.INTENSITY_CLASSES)
        arr_bin = (arr >= config.INTENSITY_PRESENT_THRESHOLD).astype(int)
        fkb = agreement.fleiss_kappa(arr_bin, [0, 1])
        fleiss_emotions[emo] = {"intensity_4class": round(fk4, 4),
                                "binary_presence": round(fkb, 4)}
    metrics["fleiss_kappa_per_emotion"] = fleiss_emotions
    visualization.plot_fleiss_per_emotion(fleiss_emotions)

    data_loader.save_json(metrics, "agreement_metrics.json")
    print("Done.")


if __name__ == "__main__":
    main()

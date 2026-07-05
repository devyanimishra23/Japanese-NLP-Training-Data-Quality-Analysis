# JAQA — Japanese Annotation Quality Analysis

**A research framework for measuring annotation quality, inter-annotator agreement, label noise,
and language-specific annotation challenges in Japanese NLP training data.**

<p align="center">
  <img src="figures/kappa_heatmap.png" width="420"/>
  <img src="figures/drift_over_time.png" width="420"/>
</p>

---

## 1. Motivation

High-quality labeled data is the foundation of supervised NLP, yet annotation quality is rarely
audited systematically — especially for **Japanese**, where orthographic variation (kanji /
hiragana / katakana / full- and half-width forms), the absence of whitespace segmentation,
frequent subject omission, and culturally indirect expression of emotion all make subjective
labeling harder than in English. This project performs a full **data-quality audit** of a real,
publicly available Japanese dataset and quantifies:

| Dimension | Methods |
|---|---|
| Annotation consistency | Pairwise % agreement, agreement matrices |
| Inter-annotator agreement | Cohen's κ (unweighted + quadratic-weighted), Fleiss' κ, Krippendorff's α |
| Annotation noise | Confident-learning-style label-noise detection, disagreement entropy |
| Semantic ambiguity | Full-disagreement items, neutral-boundary analysis, text-length effects |
| Dataset integrity | Duplicate detection (exact + near), missing-label audit |
| Annotation drift | Agreement and label distribution over time (2015–2020) |
| Language-specific challenges | Morphological analysis (fugashi/MeCab + UniDic), character-type profiling, Unicode/NFKC normalization audit |
| Cultural context | Writer-vs-reader emotion gap (private states), emoji/kaomoji ambiguity |

## 2. Dataset — WRIME v2

We use **[WRIME](https://github.com/ids-cv/wrime)** (Kajiwara et al., NAACL 2021; Suzuki et al.,
LREC 2022): 35,000 Japanese SNS posts written by 60 crowdworkers. Every post carries:

- **Subjective labels** from the *writer* (self-reported emotional state), and
- **Objective labels** from *3 trained reader annotators*,

for **sentiment polarity** (−2 strong-negative … +2 strong-positive) and the intensity (0–3) of
the **8 Plutchik emotions** (joy, sadness, anticipation, surprise, anger, fear, disgust, trust).
The writer/reader design makes WRIME uniquely suited to studying the gap between *expressed* and
*perceived* affect — a gap with a strong cultural component in Japanese (honne/tatemae).

> The dataset is distributed by its authors for research use. `scripts/download_data.py`
> fetches it directly from the official GitHub repository.

## 3. Repository structure

```
japanese-annotation-quality/
├── README.md
├── LICENSE
├── CITATION.cff
├── requirements.txt
├── data/
│   ├── raw/                     # wrime-ver2.tsv (downloaded)
│   └── processed/               # normalized / tokenized parquet files
├── src/jaqa/                    # importable analysis library
│   ├── __init__.py
│   ├── config.py                # paths, constants, plotting style
│   ├── data_loader.py           # loading, schema tidying, missing-label audit
│   ├── preprocessing.py         # Unicode/NFKC normalization, character-type analysis
│   ├── tokenization.py          # fugashi (MeCab + UniDic) morphological analysis
│   ├── agreement.py             # Cohen/Fleiss/Krippendorff, agreement & confusion matrices
│   ├── quality.py               # label noise, duplicates, drift, disagreement entropy
│   ├── error_analysis.py        # annotation-error taxonomy & categorization
│   └── visualization.py         # publication-quality figures
├── scripts/                     # reproducible pipeline (run in order, or run_all.py)
│   ├── download_data.py
│   ├── 01_run_eda.py
│   ├── 02_run_linguistic_analysis.py
│   ├── 03_run_agreement.py
│   ├── 04_run_quality_checks.py
│   ├── 05_run_error_analysis.py
│   └── run_all.py
├── notebooks/
│   └── 01_exploratory_analysis.ipynb
├── tests/
│   └── test_agreement.py        # unit tests against hand-computed κ values
├── figures/                     # generated publication-quality figures (300 dpi)
├── results/                     # generated metrics (JSON / CSV)
├── docs/
│   └── report.md                # full research report
└── slides/
    └── annotation_quality_slides.pptx
```

## 4. Installation

```bash
git clone <this-repo>
cd japanese-annotation-quality
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
```

`fugashi` + `unidic-lite` provide MeCab-compatible morphological analysis with no system
dependencies. For Japanese text in figures, install a CJK font (e.g. `fonts-noto-cjk`).

## 5. Reproducing the analysis

```bash
python scripts/download_data.py        # fetch WRIME v2 (~8 MB TSV)
python scripts/run_all.py              # full pipeline: EDA → linguistics → agreement → quality → errors
```

Individual stages can be run separately (`scripts/01_…` … `scripts/05_…`). All metrics land in
`results/`, all figures in `figures/`, and the report in `docs/report.md`.

Run the unit tests:

```bash
python -m pytest tests/ -q
```

## 6. Headline findings

(Full numbers in [`docs/report.md`](docs/report.md); regenerated on every run.)

- **Exact 5-class sentiment labels are unreliable, ordinal position is not.** Nominal
  agreement between readers is *slight* (Fleiss' κ = 0.19; mean pairwise Cohen's κ = 0.22;
  only 19.2 % of posts get identical labels from all 3 readers), but quadratic-weighted
  κ = 0.61 and ordinal Krippendorff's α = 0.65 — disagreement is overwhelmingly between
  *adjacent* scale points, not polarity flips (polarity contradictions: only 4.4 % of posts).
- **The neutral boundary is the dominant failure mode**: 51.9 % of all posts involve a
  neutral-vs-polar reader disagreement — more than twice the intensity-only category (24.5 %).
- **Writer–reader gap (cultural/subjectivity effect)**: 10.3 % of posts differ by ≥ 2 scale
  points between the writer's self-label and the reader average; quadratic-weighted
  writer–reader κ (0.55) is consistently below reader–reader κ (0.61). Readers systematically
  under-perceive writer-reported emotion — especially anger, fear and trust.
- **Severe label noise ≈ 3.8 %** (confident-learning flag with ≥ 2-point model–label
  contradiction); the confident-joint upper bound including ordinal ambiguity is 27.8 %.
- **Duplicates carry contradictory labels**: 251 exact-duplicate rows in 93 groups; 18.3 %
  of duplicate groups have conflicting majority labels — direct evidence of annotation noise.
- **Annotation drift is real**: reader agreement fell from κ ≈ 0.32 (2011) to ≈ 0.12 (2014)
  before stabilizing ≈ 0.19, while the neutral-label rate climbed from ~28 % to ~39 % by 2020.
- **Language-specific ambiguity sources**: posts with ellipsis (…) and emoji/kaomoji are
  ×1.33 / ×1.29 enriched among disagreements; longer posts are markedly harder (full
  agreement 29.6 % for ≤ 5-token posts vs 15.3 % for 41–80 tokens); NFKC normalization
  alters 32.9 % of raw texts, exposing heavy orthographic variation.

## 7. Citing

If you use this analysis framework, please cite the WRIME papers (see `CITATION.cff`):
Kajiwara et al. (NAACL 2021) *WRIME: A New Dataset for Emotional Intensity Estimation with
Subjective and Objective Annotations*; Suzuki et al. (LREC 2022) for ver. 2.

## 8. License

Code: MIT (see `LICENSE`). The WRIME dataset itself remains under its authors' research-use
terms and is **not** redistributed in this repository.

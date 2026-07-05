# Annotation Quality in Japanese NLP Training Data
## A Data-Quality Audit of the WRIME v2 Emotion & Sentiment Corpus

**JAQA — Japanese Annotation Quality Analysis** · July 2026

---

## Abstract

We present a systematic annotation-quality audit of WRIME v2, a widely used Japanese
sentiment/emotion corpus of 35,000 SNS posts labeled by each post's writer and by three
trained reader annotators. Combining chance-corrected agreement statistics (Cohen's κ,
Fleiss' κ, Krippendorff's α), confident-learning label-noise detection, duplicate analysis,
temporal drift analysis, and morphological/orthographic profiling with MeCab-compatible
tooling, we find that (i) exact 5-class sentiment labels show only *slight* nominal
agreement (Fleiss' κ = 0.19) while ordinal agreement is *moderate-to-substantial*
(quadratic-weighted κ = 0.61, ordinal α = 0.65), implying that the scale — not the
annotators — is the main reliability bottleneck; (ii) the neutral/polar boundary accounts
for the majority of disagreements (51.9 % of posts); (iii) ~3.8 % of majority labels are
severe label-noise candidates and 18.3 % of exact-duplicate groups carry contradictory
labels; (iv) agreement drifted measurably across the 2011–2020 collection period; and
(v) Japanese-specific phenomena — ellipsis-marked understatement, emoji/kaomoji, heavy
orthographic variation (NFKC alters 32.9 % of texts) — are significant ambiguity
amplifiers, while the writer–reader gap (10.3 % of posts ≥ 2 points apart) quantifies the
cultural difficulty of recovering privately held emotion from indirect Japanese SNS text.
We close with concrete recommendations for annotation-protocol and model-training design.

---

## 1. Introduction

Supervised Japanese NLP inherits every weakness of its labeled data, yet dataset audits
remain rare. Japanese poses specific challenges for subjective annotation:

1. **Orthographic multiplicity.** Four scripts (kanji, hiragana, katakana, Latin) plus
   full-/half-width variants mean that "the same" text has many surface forms.
2. **No whitespace segmentation.** Token-level statistics require morphological analysis.
3. **Pragmatic indirectness.** Emotion is often conveyed by understatement, ellipsis (…),
   kaomoji, and context rather than explicit lexical markers — the *honne/tatemae*
   distinction makes the writer's private state (本音) hard for third parties to recover.
4. **Subject omission.** Frequent zero-pronouns increase reliance on world knowledge.

WRIME v2 is uniquely suited to studying these effects because every post carries both a
**subjective** label (the writer's own emotional state) and **objective** labels (three
trained readers), for sentiment polarity (−2…+2) and eight Plutchik emotion intensities
(0–3).

**Research questions.**
RQ1 How consistent are trained annotators on Japanese subjective labels?
RQ2 Where does disagreement concentrate (error taxonomy)?
RQ3 How much detectable label noise, duplication, and missing data does the corpus contain?
RQ4 Is annotation quality stable over the collection period (drift)?
RQ5 Which language- and culture-specific factors predict annotation difficulty?

## 2. Data

| Property | Value |
|---|---|
| Corpus | WRIME v2 (Kajiwara et al. 2021; Suzuki et al. 2022) |
| Posts | 35,000 Japanese SNS posts |
| Writers | 60 crowdworkers (subjective self-labels) |
| Readers | 3 trained annotators (objective labels) |
| Sentiment scale | −2, −1, 0, +1, +2 |
| Emotions | Joy, Sadness, Anticipation, Surprise, Anger, Fear, Disgust, Trust (0–3) |
| Time span | Feb 2011 – Nov 2020 |
| Splits | 30,000 train / 2,500 dev / 2,500 test |

**Integrity audit (RQ3).** Zero missing labels and zero out-of-range values across all
44 annotation columns; zero empty texts; all timestamps parse. Structural completeness is
excellent — quality issues in WRIME are *semantic*, not mechanical.

## 3. Methods

- **Agreement** (`src/jaqa/agreement.py`): percent agreement, Cohen's κ (unweighted,
  quadratic), Fleiss' κ, Krippendorff's α (nominal, ordinal). Cohen's and Fleiss' κ are
  implemented from first principles and unit-tested against Fleiss' (1971) worked example
  and `sklearn` weighted κ (`tests/test_agreement.py`).
- **Label noise** (`src/jaqa/quality.py`): confident learning (Northcutt et al. 2021 style)
  with out-of-fold probabilities from char n-gram (2–4) TF-IDF + logistic regression on the
  reader-majority label; per-class self-confidence thresholds; *severe* noise additionally
  requires a ≥ 2-point model–label contradiction to separate noise from ordinal subjectivity.
- **Duplicates**: exact match after NFKC + whitespace canonicalization; near-duplicates via
  char 3–5-gram TF-IDF 1-NN cosine ≥ 0.90.
- **Drift**: yearly Fleiss' κ, mean pairwise Cohen's κ, raw agreement, label distribution.
- **Linguistics**: fugashi (MeCab) + UniDic morphological analysis; character-type
  profiling over Unicode ranges; NFKC normalization audit; kaomoji/emoji/ellipsis detection.
- **Error taxonomy** (`src/jaqa/error_analysis.py`): every reader disagreement is assigned
  the most severe of {POLARITY_FLIP, NEUTRAL_BOUNDARY, INTENSITY_ONLY}; WRITER_READER_GAP
  (≥ 2 points) is tracked separately; four ambiguity modifiers are tested for enrichment.

## 4. Results

### 4.1 Inter-annotator agreement (RQ1)

| Metric (sentiment, 3 readers) | Value | Interpretation |
|---|---|---|
| Raw full 3-way agreement | 19.2 % | — |
| Mean pairwise Cohen's κ | 0.224 | fair |
| Fleiss' κ | 0.195 | slight |
| Krippendorff's α (nominal) | 0.195 | low |
| **Cohen's κ, quadratic-weighted** | **0.609** | moderate/substantial |
| **Krippendorff's α (ordinal)** | **0.645** | acceptable for tentative use |
| Writer–reader κ (quadratic) | 0.554 | below reader–reader |

![Agreement matrices](../figures/kappa_heatmap.png)

The nominal-vs-ordinal contrast is the central finding: annotators rarely produce
*identical* 5-class labels but almost always land within one scale point of each other.
The 5-point scale over-partitions a continuum; exact labels should not be treated as gold.

**Per-emotion agreement** (Fleiss' κ, binary presence at intensity ≥ 2) ranges from
Joy = 0.50 (moderate) down to low-frequency, high-subjectivity emotions (Anger, Fear,
Trust, Disgust ≤ 0.31) — readers agree about overt joy but not about covert negative
affect (fig. `fleiss_per_emotion.png`).

### 4.2 Error taxonomy (RQ2)

| Category | % of corpus | Reading |
|---|---|---|
| NEUTRAL_BOUNDARY | 51.9 % | neutral vs weak-polar confusion dominates |
| INTENSITY_ONLY | 24.5 % | same polarity, different strength |
| POLARITY_FLIP | 4.4 % | genuine semantic conflict — rare |
| FULL_AGREEMENT | 19.2 % | — |
| WRITER_READER_GAP (≥2 pts) | 10.3 % | subjective/objective divergence |

![Error categories](../figures/error_categories.png)

Confusion matrices confirm the pattern: Reader1-vs-Reader2 mass concentrates on the
diagonal ± 1; the writer-vs-reader-majority matrix shows writers assigning ±2 labels that
readers compress toward 0/±1 — readers *flatten* emotional intensity they cannot verify.

### 4.3 Label noise, duplicates, missing labels (RQ3)

- **Severe label noise: 1,311 posts (3.75 %)** — confidently misclassified by ≥ 2 scale
  points (e.g. text the model and two readers see as positive, labeled negative).
  Confident-joint upper bound (including adjacent-class ambiguity): 27.8 %.
  Noise flags concentrate in the ±2 extreme classes, whose per-class self-confidence
  thresholds (0.15 / 0.21) are far below neutral's (0.48) — extreme classes are both rare
  and unreliable.
- **Duplicates: 251 exact-duplicate rows** (93 groups, largest = 24 copies) and 421
  near-duplicate pairs (cosine ≥ 0.90). **17/93 duplicate groups (18.3 %) carry
  conflicting majority labels** — the same text received different gold labels, a direct,
  assumption-free measurement of annotation noise and a train/test leakage risk.
- **Missing labels: 0**; out-of-range: 0.

### 4.4 Annotation drift (RQ4)

![Drift](../figures/drift_over_time.png)

Reader agreement declines from Fleiss' κ = 0.32 (2011, n = 266) to 0.12 (2014), then
stabilizes at ≈ 0.19 for 2016–2020 as volume scales up (16,327 posts in 2020). Meanwhile
the neutral-label rate climbs from ~28 % (2013) to ~39 % (2019–2020) and mean reader
sentiment oscillates by ±0.25 across years. Because posts are annotated per collection
wave, these shifts mix genuine content drift with guideline/annotator-pool drift — either
way, models trained on this corpus see a non-stationary label function.

### 4.5 Language-specific and cultural factors (RQ5)

**Morphology & orthography** (fugashi/MeCab + UniDic): mean 23.5 tokens/post; POS profile
dominated by nouns, particles and auxiliaries as expected for SNS Japanese; corpus
characters are 48 % hiragana / 20 % kanji / 8 % katakana with a long tail of symbols.
**NFKC normalization changes 32.9 % of texts** (full-width alphanumerics in 955 posts,
mixed-width punctuation throughout) — pipelines that skip Unicode normalization silently
fragment the feature space.

**Ambiguity modifiers** (enrichment among disagreements vs agreements):

| Modifier | Enrichment | Note |
|---|---|---|
| Ellipsis (…) | ×1.33 | understatement/irony marker |
| Emoji / kaomoji | ×1.29 | pictographic affect is read inconsistently |
| Question form | ×0.61 | questions reliably read as neutral |
| Short text (≤ 5 tokens) | ×0.57 | short posts are *easier* |

Contrary to the naive expectation, short posts show the **highest** full agreement
(29.6 % for ≤ 5 tokens vs 15.3 % for 41–80 tokens): short Japanese SNS posts are mostly
plain status updates, while long posts mix multiple affective clauses that annotators
weight differently. Ambiguity in this corpus is *compositional*, not lexical.

**Cultural gap.** The writer–reader design quantifies what annotation guidelines usually
hide: third parties cannot recover self-reported affect from indirect Japanese text.
Writers report intensity-≥2 anger ~4× and fear ~3× more often than readers perceive it;
10.3 % of posts differ by ≥ 2 scale points. "Objective" labels are systematically
compressed toward neutral relative to ground-truth private states.

## 5. Recommendations

1. **Do not train/evaluate on exact 5-class labels as gold.** Use ordinal-aware losses
   and report quadratic-weighted κ / α, or collapse to 3 classes (the neutral boundary is
   where reliability dies).
2. **Model label distributions, not point labels.** With 3 readers per item, soft labels
   (or CrowdTruth-style item weights from `disagreement_entropy`) retain the signal that
   80.8 % of items carry.
3. **Deduplicate before splitting.** 93 exact-duplicate groups — some spanning splits and
   18.3 % with conflicting labels — should be canonicalized (results/duplicate_report.json).
4. **Re-adjudicate the 1,311 severe-noise flags** (results/flagged_noise_examples.csv):
   a targeted 4 % re-annotation pass is cheap and removes the highest-damage errors.
5. **Monitor drift during collection.** Yearly κ tracking would have caught the 2011→2014
   agreement collapse in-flight; annotation projects should treat κ as a control chart.
6. **Normalize Unicode (NFKC) in every Japanese pipeline** and log the change rate.
7. **Write guidelines for ellipsis, emoji and multi-clause posts** — the measured
   ambiguity amplifiers — with worked examples; treat writer-vs-reader framing as an
   explicit design decision, not an afterthought.

## 6. Limitations

The noise detector shares features with plausible downstream models, so "severe noise" is
partly model-relative; reader identity is positional (Reader1–3 may not be constant
individuals across the decade, which conservatively *understates* per-person consistency);
kaomoji detection is heuristic; drift conflates content and protocol change. All analyses
are reproducible from `scripts/run_all.py`.

## 7. References

- Kajiwara, T., Chu, C., Takemura, N., Nakashima, Y., Nagahara, H. (2021). *WRIME: A New
  Dataset for Emotional Intensity Estimation with Subjective and Objective Annotations.*
  NAACL-HLT 2021.
- Suzuki, H. et al. (2022). *A Japanese Dataset for Subjective and Objective Sentiment
  Polarity Classification in Micro Blog Domain.* LREC 2022.
- Fleiss, J. L. (1971). *Measuring nominal scale agreement among many raters.* Psych. Bull.
- Cohen, J. (1960). *A coefficient of agreement for nominal scales.* EPM.
- Krippendorff, K. (2004). *Content Analysis.* Sage.
- Landis, J. R., Koch, G. G. (1977). *The measurement of observer agreement for
  categorical data.* Biometrics.
- Northcutt, C., Jiang, L., Chuang, I. (2021). *Confident Learning: Estimating Uncertainty
  in Dataset Labels.* JAIR.
- McCann, P. (2020). *fugashi, a Tool for Tokenizing Japanese in Python.* NLP-OSS.

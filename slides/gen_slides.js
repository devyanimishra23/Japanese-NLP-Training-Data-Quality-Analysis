/* Build annotation_quality_slides.pptx — JAQA research deck */
const pptxgen = require("pptxgenjs");

const INK = "1B2A41";      // deep indigo (dominant)
const VERM = "C1440E";     // shu-iro vermilion accent
const GOLD = "C9A227";
const TEAL = "2E7F84";
const LIGHT = "FFFFFF";
const TINT = "EEF1F6";     // indigo tint for cards
const MUTE = "5B6472";

const HFONT = "Cambria";
const BFONT = "Calibri";
const FIG = "../figures/";

const p = new pptxgen();
p.layout = "LAYOUT_16x9";
p.author = "JAQA";
p.title = "Annotation Quality in Japanese NLP Training Data";

const shadow = () => ({ type: "outer", color: "000000", blur: 7, offset: 2, angle: 45, opacity: 0.14 });

function card(s, x, y, w, h, fill = LIGHT) {
  s.addShape(p.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, fill: { color: fill }, rectRadius: 0.06, line: { type: "none" }, shadow: shadow(),
  });
}
function stat(s, x, y, w, num, label, color = VERM, numSize = 40, dark = false) {
  s.addText(num, { x, y, w, h: 0.72, fontSize: numSize, bold: true, color, fontFace: HFONT, align: "center", margin: 0 });
  s.addText(label, { x, y: y + 0.72, w, h: 0.62, fontSize: 11, color: dark ? "C9D4E4" : MUTE, fontFace: BFONT, align: "center", valign: "top", margin: 0 });
}

/* ---------------- 1. Title ---------------- */
let s = p.addSlide();
s.background = { color: INK };
s.addShape(p.shapes.OVAL, { x: 7.55, y: -1.5, w: 4.6, h: 4.6, fill: { color: "24354F" }, line: { type: "none" } });
s.addShape(p.shapes.OVAL, { x: 8.45, y: -0.62, w: 2.8, h: 2.8, fill: { color: VERM }, line: { type: "none" } });
s.addText("値 · 質 · 信頼", { x: 8.45, y: 0.25, w: 2.8, h: 0.6, align: "center", fontSize: 15, color: "FFFFFF", fontFace: BFONT, margin: 0 });
s.addText("DATA QUALITY AUDIT · WRIME v2", { x: 0.7, y: 1.35, w: 8, h: 0.4, fontSize: 13, color: GOLD, fontFace: BFONT, charSpacing: 3, bold: true, margin: 0 });
s.addText("Annotation Quality in\nJapanese NLP Training Data", { x: 0.7, y: 1.8, w: 8.4, h: 1.85, fontSize: 40, bold: true, color: "FFFFFF", fontFace: HFONT, margin: 0 });
s.addText("Inter-annotator agreement · label noise · drift · language-specific ambiguity\n35,000 Japanese SNS posts · 60 writers · 3 reader annotators · 2011–2020", {
  x: 0.7, y: 3.75, w: 8.2, h: 0.9, fontSize: 15, color: "C9D4E4", fontFace: BFONT, margin: 0 });
s.addText("JAQA — Japanese Annotation Quality Analysis  ·  July 2026", { x: 0.7, y: 5.05, w: 8, h: 0.35, fontSize: 11, color: "8A97AC", fontFace: BFONT, margin: 0 });

/* ---------------- 2. Why Japanese is hard ---------------- */
s = p.addSlide();
s.background = { color: LIGHT };
s.addText("Why Japanese annotation is hard", { x: 0.55, y: 0.32, w: 9, h: 0.6, fontSize: 30, bold: true, color: INK, fontFace: HFONT, margin: 0 });
const challenges = [
  ["字", "Orthographic multiplicity", "Kanji, hiragana, katakana, Latin + full/half-width variants — NFKC normalization alters 32.9% of raw posts."],
  ["語", "No whitespace segmentation", "Token statistics require morphological analysis (MeCab / fugashi + UniDic); 23.5 tokens per post on average."],
  ["心", "Pragmatic indirectness", "Emotion carried by understatement, ellipsis (…), kaomoji — honne (private feeling) vs tatemae (public face)."],
  ["省", "Subject omission", "Zero-pronouns force annotators to rely on world knowledge and context that readers may not share."],
];
challenges.forEach((c, i) => {
  const x = 0.55 + (i % 2) * 4.6, y = 1.15 + Math.floor(i / 2) * 1.95;
  card(s, x, y, 4.35, 1.75, TINT);
  s.addShape(p.shapes.OVAL, { x: x + 0.22, y: y + 0.25, w: 0.62, h: 0.62, fill: { color: i % 2 ? VERM : INK }, line: { type: "none" } });
  s.addText(c[0], { x: x + 0.22, y: y + 0.25, w: 0.62, h: 0.62, align: "center", valign: "middle", fontSize: 20, bold: true, color: "FFFFFF", fontFace: HFONT, margin: 0 });
  s.addText(c[1], { x: x + 1.0, y: y + 0.18, w: 3.2, h: 0.35, fontSize: 15, bold: true, color: INK, fontFace: BFONT, margin: 0 });
  s.addText(c[2], { x: x + 1.0, y: y + 0.56, w: 3.2, h: 1.1, fontSize: 11, color: MUTE, fontFace: BFONT, valign: "top", margin: 0 });
});
s.addText("Question: how reliable are human labels under these conditions — and where exactly do they fail?", {
  x: 0.55, y: 5.08, w: 9, h: 0.4, fontSize: 13, italic: true, color: VERM, fontFace: BFONT, margin: 0 });

/* ---------------- 3. Dataset & method ---------------- */
s = p.addSlide();
s.background = { color: LIGHT };
s.addText("WRIME v2: subjective + objective labels", { x: 0.55, y: 0.32, w: 9, h: 0.6, fontSize: 30, bold: true, color: INK, fontFace: HFONT, margin: 0 });
card(s, 0.55, 1.12, 4.5, 4.15, TINT);
s.addText("The corpus", { x: 0.85, y: 1.32, w: 4, h: 0.35, fontSize: 16, bold: true, color: INK, fontFace: BFONT, margin: 0 });
s.addText([
  { text: "35,000 Japanese SNS posts, 2011–2020", options: { bullet: true, breakLine: true } },
  { text: "Sentiment −2…+2 and 8 Plutchik emotion intensities (0–3)", options: { bullet: true, breakLine: true } },
  { text: "Writer self-labels (subjective, 60 writers)", options: { bullet: true, breakLine: true } },
  { text: "3 trained reader annotators per post (objective)", options: { bullet: true, breakLine: true } },
  { text: "Unique design: measures the gap between expressed and perceived emotion", options: { bullet: true } },
], { x: 0.85, y: 1.72, w: 3.95, h: 3.4, fontSize: 12.5, color: "333B47", fontFace: BFONT, paraSpaceAfter: 8, valign: "top" });
card(s, 5.35, 1.12, 4.1, 4.15, LIGHT);
s.addText("The audit pipeline", { x: 5.65, y: 1.32, w: 3.6, h: 0.35, fontSize: 16, bold: true, color: INK, fontFace: BFONT, margin: 0 });
const steps = [
  ["1", "EDA + missing-label audit"],
  ["2", "Morphology & Unicode (fugashi/MeCab, NFKC)"],
  ["3", "Agreement: Cohen κ, Fleiss κ, Krippendorff α"],
  ["4", "Noise, duplicates, drift (confident learning)"],
  ["5", "Error taxonomy & cultural-gap analysis"],
];
steps.forEach((st, i) => {
  const y = 1.85 + i * 0.68;
  s.addShape(p.shapes.OVAL, { x: 5.65, y, w: 0.42, h: 0.42, fill: { color: TEAL }, line: { type: "none" } });
  s.addText(st[0], { x: 5.65, y, w: 0.42, h: 0.42, align: "center", valign: "middle", fontSize: 14, bold: true, color: "FFFFFF", fontFace: BFONT, margin: 0 });
  s.addText(st[1], { x: 6.22, y: y - 0.05, w: 3.15, h: 0.55, fontSize: 12, color: "333B47", fontFace: BFONT, valign: "middle", margin: 0 });
});

/* ---------------- 4. Headline agreement numbers ---------------- */
s = p.addSlide();
s.background = { color: LIGHT };
s.addText("Agreement: the scale is the bottleneck", { x: 0.55, y: 0.32, w: 9, h: 0.6, fontSize: 30, bold: true, color: INK, fontFace: HFONT, margin: 0 });
card(s, 0.55, 1.15, 2.9, 1.7); stat(s, 0.55, 1.38, 2.9, "0.19", "Fleiss' κ — exact 5-class label\n(“slight” agreement)", VERM);
card(s, 3.6, 1.15, 2.9, 1.7); stat(s, 3.6, 1.38, 2.9, "0.61", "quadratic-weighted Cohen's κ\n(ordinal position)", TEAL);
card(s, 6.65, 1.15, 2.9, 1.7); stat(s, 6.65, 1.38, 2.9, "19.2%", "posts where all 3 readers give\nthe identical label", INK);
s.addChart(p.charts.BAR, [{
  name: "Agreement", labels: ["Fleiss κ (nominal)", "Mean pairwise κ", "Kripp. α (nominal)", "Weighted κ (quad.)", "Kripp. α (ordinal)"],
  values: [0.195, 0.224, 0.195, 0.609, 0.645],
}], {
  x: 0.55, y: 3.1, w: 5.7, h: 2.25, barDir: "bar",
  chartColors: [INK], chartArea: { fill: { color: "FFFFFF" } },
  catAxisLabelColor: MUTE, valAxisLabelColor: MUTE, catAxisLabelFontSize: 10, valAxisLabelFontSize: 10,
  valAxisMaxVal: 0.8, valAxisMinVal: 0, valGridLine: { color: "E2E8F0", size: 0.5 }, catGridLine: { style: "none" },
  showValue: true, dataLabelPosition: "outEnd", dataLabelColor: "1E293B", dataLabelFontSize: 10, showLegend: false,
});
s.addText([
  { text: "Readers rarely give identical labels but almost always land within one scale point.", options: { breakLine: true, bold: true, color: INK } },
  { text: "The 5-point scale over-partitions a continuum — exact labels should not be treated as gold. Polarity contradictions occur in only 4.4% of posts.", options: { color: MUTE } },
], { x: 6.5, y: 3.2, w: 3.05, h: 2.1, fontSize: 12.5, fontFace: BFONT, valign: "top", paraSpaceAfter: 8 });

/* ---------------- 5. Agreement matrices figure ---------------- */
s = p.addSlide();
s.background = { color: LIGHT };
s.addText("Pairwise agreement & confusion structure", { x: 0.55, y: 0.32, w: 9, h: 0.6, fontSize: 30, bold: true, color: INK, fontFace: HFONT, margin: 0 });
// kappa_heatmap.png 3254x1225
s.addImage({ path: FIG + "kappa_heatmap.png", x: 0.55, y: 1.2, w: 8.9, h: 3.35, sizing: { type: "contain", w: 8.9, h: 3.35 } });
s.addText([
  { text: "Writer rows are consistently darker than reader–reader cells: ", options: { bold: true, color: INK } },
  { text: "external annotators recover the writer's private state worse (weighted κ 0.55) than they agree with each other (0.61). Disagreement mass sits on the ±1 off-diagonal.", options: { color: MUTE } },
], { x: 0.55, y: 4.7, w: 8.9, h: 0.8, fontSize: 12.5, fontFace: BFONT, valign: "top" });

/* ---------------- 6. Error taxonomy ---------------- */
s = p.addSlide();
s.background = { color: LIGHT };
s.addText("Where disagreement lives: an error taxonomy", { x: 0.55, y: 0.32, w: 9, h: 0.6, fontSize: 30, bold: true, color: INK, fontFace: HFONT, margin: 0 });
s.addChart(p.charts.BAR, [{
  name: "% of corpus", labels: ["Full agreement", "Polarity flip", "Intensity only", "Neutral boundary"],
  values: [19.2, 4.4, 24.5, 51.9],
}], {
  x: 0.55, y: 1.2, w: 5.4, h: 3.9, barDir: "bar",
  chartColors: [TEAL], chartArea: { fill: { color: "FFFFFF" } },
  catAxisLabelColor: MUTE, valAxisLabelColor: MUTE, catAxisLabelFontSize: 11, valAxisLabelFontSize: 10,
  valGridLine: { color: "E2E8F0", size: 0.5 }, catGridLine: { style: "none" },
  showValue: true, dataLabelPosition: "outEnd", dataLabelColor: "1E293B", dataLabelFontSize: 11, showLegend: false,
  valAxisMaxVal: 60,
});
card(s, 6.25, 1.2, 3.3, 1.8, TINT);
s.addText("51.9%", { x: 6.25, y: 1.42, w: 3.3, h: 0.7, fontSize: 38, bold: true, color: VERM, fontFace: HFONT, align: "center", margin: 0 });
s.addText("of all posts involve a neutral-vs-polar reader conflict — the dominant failure mode", { x: 6.5, y: 2.12, w: 2.8, h: 0.8, fontSize: 11.5, color: MUTE, fontFace: BFONT, align: "center", valign: "top", margin: 0 });
card(s, 6.25, 3.25, 3.3, 1.85, LIGHT);
s.addText("10.3%", { x: 6.25, y: 3.47, w: 3.3, h: 0.7, fontSize: 38, bold: true, color: INK, fontFace: HFONT, align: "center", margin: 0 });
s.addText("writer–reader gap ≥ 2 scale points: readers flatten emotion they cannot verify (honne vs tatemae, measured)", { x: 6.45, y: 4.17, w: 2.9, h: 0.9, fontSize: 11.5, color: MUTE, fontFace: BFONT, align: "center", valign: "top", margin: 0 });

/* ---------------- 7. Noise & duplicates ---------------- */
s = p.addSlide();
s.background = { color: LIGHT };
s.addText("Label noise & integrity defects", { x: 0.55, y: 0.32, w: 9, h: 0.6, fontSize: 30, bold: true, color: INK, fontFace: HFONT, margin: 0 });
s.addImage({ path: FIG + "noise_detection.png", x: 0.55, y: 1.18, w: 6.15, h: 2.42, sizing: { type: "contain", w: 6.15, h: 2.42 } });
card(s, 7.0, 1.18, 2.55, 1.28);
s.addText("3.75%", { x: 7.0, y: 1.28, w: 2.55, h: 0.5, fontSize: 27, bold: true, color: VERM, fontFace: HFONT, align: "center", margin: 0 });
s.addText("severe label noise (confident learning, ≥2-pt conflict)", { x: 7.15, y: 1.8, w: 2.25, h: 0.6, fontSize: 9.5, color: MUTE, fontFace: BFONT, align: "center", valign: "top", margin: 0 });
card(s, 7.0, 2.6, 2.55, 1.28);
s.addText("0", { x: 7.0, y: 2.7, w: 2.55, h: 0.5, fontSize: 27, bold: true, color: TEAL, fontFace: HFONT, align: "center", margin: 0 });
s.addText("missing or out-of-range labels across 44 annotation columns", { x: 7.15, y: 3.22, w: 2.25, h: 0.6, fontSize: 9.5, color: MUTE, fontFace: BFONT, align: "center", valign: "top", margin: 0 });
const dupRow = [
  ["251", "exact-duplicate rows (93 groups, largest = 24 copies)"],
  ["421", "near-duplicate pairs (char n-gram cosine ≥ 0.90)"],
  ["18.3%", "duplicate groups with conflicting gold labels — direct evidence of noise + leakage risk"],
];
dupRow.forEach((d, i) => {
  const x = 0.55 + i * 3.05;
  card(s, x, 3.95, 2.85, 1.4, TINT);
  s.addText(d[0], { x: x + 0.2, y: 4.1, w: 1.05, h: 0.55, fontSize: 24, bold: true, color: INK, fontFace: HFONT, margin: 0 });
  s.addText(d[1], { x: x + 1.25, y: 4.08, w: 1.5, h: 1.2, fontSize: 9.5, color: MUTE, fontFace: BFONT, valign: "top", margin: 0 });
});

/* ---------------- 8. Drift ---------------- */
s = p.addSlide();
s.background = { color: LIGHT };
s.addText("Annotation drift, 2011 → 2020", { x: 0.55, y: 0.32, w: 9, h: 0.6, fontSize: 30, bold: true, color: INK, fontFace: HFONT, margin: 0 });
s.addImage({ path: FIG + "drift_over_time.png", x: 0.7, y: 1.15, w: 8.6, h: 3.5, sizing: { type: "contain", w: 8.6, h: 3.5 } });
s.addText([
  { text: "Agreement fell from κ = 0.32 (2011) to 0.12 (2014) and stabilized near 0.19; the neutral-label rate climbed from ~28% to ~39%. ", options: { bold: true, color: INK } },
  { text: "Models trained on this corpus learn a non-stationary label function — κ should be tracked like a control chart during collection.", options: { color: MUTE } },
], { x: 0.55, y: 4.75, w: 8.9, h: 0.75, fontSize: 12.5, fontFace: BFONT, valign: "top" });

/* ---------------- 9. Language & culture-specific findings ---------------- */
s = p.addSlide();
s.background = { color: LIGHT };
s.addText("Language-specific ambiguity, measured", { x: 0.55, y: 0.32, w: 9, h: 0.6, fontSize: 30, bold: true, color: INK, fontFace: HFONT, margin: 0 });
s.addChart(p.charts.BAR, [{
  name: "Enrichment among disagreements (×)", labels: ["Short text (≤5 tokens)", "Question form", "Emoji / kaomoji", "Ellipsis (…)"],
  values: [0.57, 0.61, 1.29, 1.33],
}], {
  x: 0.55, y: 1.2, w: 5.2, h: 3.0, barDir: "bar",
  chartColors: [INK], chartArea: { fill: { color: "FFFFFF" } },
  catAxisLabelColor: MUTE, valAxisLabelColor: MUTE, catAxisLabelFontSize: 10.5, valAxisLabelFontSize: 10,
  valGridLine: { color: "E2E8F0", size: 0.5 }, catGridLine: { style: "none" },
  showValue: true, dataLabelPosition: "outEnd", dataLabelColor: "1E293B", dataLabelFontSize: 10.5, showLegend: false,
  valAxisMaxVal: 1.6,
});
s.addText("×1.0 = no effect. Ellipsis-marked understatement and pictographic affect amplify disagreement; short posts are actually easier (they are mostly neutral status updates) — ambiguity here is compositional, not lexical.", {
  x: 0.62, y: 4.3, w: 5.05, h: 1.0, fontSize: 11.5, color: MUTE, fontFace: BFONT, valign: "top", margin: 0 });
card(s, 6.1, 1.2, 3.45, 1.9, TINT);
s.addText("32.9%", { x: 6.1, y: 1.4, w: 3.45, h: 0.7, fontSize: 36, bold: true, color: VERM, fontFace: HFONT, align: "center", margin: 0 });
s.addText("of raw texts change under NFKC Unicode normalization — skip it and your feature space silently fragments", { x: 6.35, y: 2.1, w: 2.95, h: 0.9, fontSize: 11.5, color: MUTE, fontFace: BFONT, align: "center", valign: "top", margin: 0 });
card(s, 6.1, 3.32, 3.45, 1.95, LIGHT);
s.addText("Joy κ = 0.50 · Anger κ ≤ 0.31", { x: 6.3, y: 3.52, w: 3.05, h: 0.45, fontSize: 15, bold: true, color: INK, fontFace: BFONT, align: "center", margin: 0 });
s.addText("Readers agree on overt joy but not covert negative affect; writers report intense anger ~4× more often than any reader perceives it.", {
  x: 6.35, y: 4.0, w: 2.95, h: 1.15, fontSize: 11.5, color: MUTE, fontFace: BFONT, align: "center", valign: "top", margin: 0 });

/* ---------------- 10. Recommendations / closing ---------------- */
s = p.addSlide();
s.background = { color: INK };
s.addText("What to do about it", { x: 0.7, y: 0.42, w: 8.6, h: 0.6, fontSize: 30, bold: true, color: "FFFFFF", fontFace: HFONT, margin: 0 });
const recs = [
  ["Ordinal, not nominal", "Train/evaluate with ordinal-aware losses; report weighted κ / α, or collapse to 3 classes."],
  ["Keep the distribution", "3 labels per item are signal — use soft labels and disagreement-entropy item weights."],
  ["Deduplicate first", "Canonicalize 93 duplicate groups before splitting; 18.3% carry conflicting labels."],
  ["Re-adjudicate 3.8%", "A targeted second pass over 1,311 flagged items removes the highest-damage noise."],
  ["Track κ as a control chart", "Yearly κ monitoring would have caught the 2011→2014 agreement collapse in-flight."],
  ["Normalize + write JP guidelines", "NFKC everywhere; explicit rules for ellipsis, emoji/kaomoji, multi-clause posts."],
];
recs.forEach((r, i) => {
  const x = 0.7 + (i % 3) * 3.0, y = 1.35 + Math.floor(i / 3) * 1.85;
  s.addShape(p.shapes.ROUNDED_RECTANGLE, { x, y, w: 2.8, h: 1.65, fill: { color: "24354F" }, rectRadius: 0.06, line: { type: "none" } });
  s.addShape(p.shapes.OVAL, { x: x + 0.18, y: y + 0.16, w: 0.4, h: 0.4, fill: { color: i % 2 ? VERM : GOLD }, line: { type: "none" } });
  s.addText(String(i + 1), { x: x + 0.18, y: y + 0.16, w: 0.4, h: 0.4, align: "center", valign: "middle", fontSize: 14, bold: true, color: INK, fontFace: BFONT, margin: 0 });
  s.addText(r[0], { x: x + 0.68, y: y + 0.16, w: 2.0, h: 0.45, fontSize: 12.5, bold: true, color: "FFFFFF", fontFace: BFONT, valign: "middle", margin: 0 });
  s.addText(r[1], { x: x + 0.18, y: y + 0.66, w: 2.45, h: 0.92, fontSize: 10, color: "C9D4E4", fontFace: BFONT, valign: "top", margin: 0 });
});
s.addText("Full report: docs/report.md · code: github repo · reproducible via scripts/run_all.py", {
  x: 0.7, y: 5.12, w: 8.6, h: 0.35, fontSize: 11, color: "8A97AC", fontFace: BFONT, margin: 0 });

p.writeFile({ fileName: "annotation_quality_slides.pptx" }).then(() => console.log("written"));

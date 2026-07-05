"""Unit tests: agreement metrics vs hand-computed / reference values."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from jaqa import agreement  # noqa: E402


def test_cohen_kappa_perfect():
    a = [0, 1, 2, 1, 0]
    assert agreement.cohen_kappa(a, a, [0, 1, 2]) == pytest.approx(1.0)


def test_cohen_kappa_textbook():
    # Classic 2x2 example: 20 yes/yes, 5 yes/no, 10 no/yes, 15 no/no
    a = ["y"] * 25 + ["n"] * 25
    b = ["y"] * 20 + ["n"] * 5 + ["y"] * 10 + ["n"] * 15
    # po = 0.70; marginals: A yes=0.5, B yes=0.6 -> pe = 0.5*0.6 + 0.5*0.4 = 0.50
    # kappa = (0.70 - 0.50) / (1 - 0.50) = 0.40
    k = agreement.cohen_kappa(a, b, ["y", "n"])
    assert k == pytest.approx(0.40, abs=1e-9)


def test_weighted_kappa_matches_sklearn():
    sklearn = pytest.importorskip("sklearn.metrics")
    rng = np.random.default_rng(0)
    a = rng.integers(-2, 3, 500)
    b = np.clip(a + rng.integers(-1, 2, 500), -2, 2)
    ours = agreement.cohen_kappa(a, b, [-2, -1, 0, 1, 2], weights="quadratic")
    ref = sklearn.cohen_kappa_score(a, b, weights="quadratic")
    assert ours == pytest.approx(ref, abs=1e-10)


def test_fleiss_kappa_wikipedia_example():
    # Fleiss (1971) worked example: 10 subjects, 14 raters, 5 categories.
    counts = np.array([
        [0, 0, 0, 0, 14], [0, 2, 6, 4, 2], [0, 0, 3, 5, 6], [0, 3, 9, 2, 0],
        [2, 2, 8, 1, 1], [7, 7, 0, 0, 0], [3, 2, 6, 3, 0], [2, 5, 3, 2, 2],
        [6, 5, 2, 1, 0], [0, 2, 2, 3, 7],
    ])
    # Expand counts into per-rater label matrix
    ratings = np.array([
        np.repeat(np.arange(5), row) for row in counts
    ])
    k = agreement.fleiss_kappa(ratings, [0, 1, 2, 3, 4])
    assert k == pytest.approx(0.210, abs=1e-3)


def test_fleiss_full_agreement():
    ratings = np.tile(np.array([[1], [0], [2]]), (1, 3))
    assert agreement.fleiss_kappa(ratings, [0, 1, 2]) == pytest.approx(1.0)


def test_percent_agreement():
    assert agreement.percent_agreement([1, 1, 0, 0], [1, 0, 0, 0]) == 0.75


def test_confusion_matrix_counts():
    m = agreement.confusion_matrix([0, 0, 1], [0, 1, 1], [0, 1])
    assert m.tolist() == [[1, 1], [0, 1]]


def test_interpret_kappa_bands():
    assert agreement.interpret_kappa(0.15) == "slight"
    assert agreement.interpret_kappa(0.45) == "moderate"
    assert agreement.interpret_kappa(0.85) == "almost perfect"

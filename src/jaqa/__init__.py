"""JAQA — Japanese Annotation Quality Analysis.

An analysis library for auditing annotation quality in Japanese NLP
training data: inter-annotator agreement, label noise, duplicates,
annotation drift, and language-specific ambiguity sources.
"""

__version__ = "1.0.0"

from . import (  # noqa: F401
    agreement,
    config,
    data_loader,
    error_analysis,
    preprocessing,
    quality,
    tokenization,
    visualization,
)

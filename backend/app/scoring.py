import os
from functools import lru_cache
from typing import Dict

import joblib
import numpy as np

from app.config import settings
from app.preprocess import extract_features

FEATURE_ORDER = [
    "word_count",
    "sentence_count",
    "avg_sentence_len",
    "type_token_ratio",
    "long_word_ratio",
    "flesch_reading_ease",
    "grade_level",
    "grammar_risk",
    "paragraph_count",
]


@lru_cache(maxsize=1)
def _load_model():
    path = settings.MODEL_PATH
    if not os.path.exists(path):
        raise RuntimeError(
            f"No trained model found at '{path}'. Run "
            "`python train_model.py` first to train the essay scoring model."
        )
    return joblib.load(path)


def _clip(value: float, low: float = 0.0, high: float = 10.0) -> float:
    return float(max(low, min(high, value)))


def score_essay(text: str) -> Dict[str, float]:
    """
    Returns a dict with overall + sub-scores (all 0-10) plus the raw
    features, so the caller (main.py) can pass everything to the LLM
    feedback step and the PDF report.
    """
    features = extract_features(text)
    vector = np.array([[features[f] for f in FEATURE_ORDER]])

    model = _load_model()
    overall = _clip(float(model.predict(vector)[0]))

    grammar_score = _clip(10 - features["grammar_risk"] * 10)
    vocabulary_score = _clip(
        (features["type_token_ratio"] * 6) + (features["long_word_ratio"] * 20)
    )
    structure_score = _clip(10 - abs(features["avg_sentence_len"] - 18) / 3)
    readability_score = _clip(features["flesch_reading_ease"] / 10)

    return {
        "overall_score": round(overall, 2),
        "grammar_score": round(grammar_score, 2),
        "vocabulary_score": round(vocabulary_score, 2),
        "structure_score": round(structure_score, 2),
        "readability_score": round(readability_score, 2),
        "features": features,
    }

from functools import lru_cache
from pathlib import Path
from typing import Any

import joblib

DEFAULT_MODEL_PATH = Path(__file__).resolve().parent.parent / "ml" / "artifacts" / "modguard_model.joblib"

TOXICITY_LABELS = [
    "toxic",
    "severe_toxic",
    "obscene",
    "threat",
    "insult",
    "identity_hate",
]


class ModelLoadError(RuntimeError):
    """Raised when the ML model artifact cannot be loaded or is invalid."""


class PredictionError(RuntimeError):
    """Raised when toxicity prediction fails."""


class MLClassifier:
    """Wrapper around the trained TF-IDF + OneVsRest Logistic Regression model."""

    def __init__(self, model_path: Path = DEFAULT_MODEL_PATH) -> None:
        self.model_path = Path(model_path)
        if not self.model_path.exists():
            raise ModelLoadError(f"Model artifact not found at: {self.model_path}")

        try:
            artifact: dict[str, Any] = joblib.load(self.model_path)
        except Exception as exc:
            raise ModelLoadError(f"Failed to load model artifact: {exc}") from exc

        if not isinstance(artifact, dict) or "model" not in artifact:
            raise ModelLoadError("Invalid model artifact format: missing 'model' key.")

        self.model = artifact["model"]
        self.labels: list[str] = list(artifact.get("labels", TOXICITY_LABELS))
        self.thresholds: dict[str, float] = dict(artifact.get("thresholds", {}))
        self.version: str = str(artifact.get("version", "unknown"))

    def predict(self, text: str) -> dict[str, Any]:
        """Predict toxicity labels and per-label scores for a single comment."""
        if not isinstance(text, str) or not text.strip():
            return {
                "labels": [],
                "scores": {label: 0.0 for label in self.labels},
            }

        try:
            probabilities = self.model.predict_proba([text])[0]
        except Exception as exc:
            raise PredictionError(f"Toxicity prediction failed: {exc}") from exc

        scores: dict[str, float] = {}
        predicted_labels: list[str] = []

        for label, prob in zip(self.labels, probabilities):
            score = round(float(prob), 4)
            scores[label] = score
            threshold = self.thresholds.get(label, 0.5)
            if score >= threshold:
                predicted_labels.append(label)

        return {
            "labels": predicted_labels,
            "scores": scores,
        }


@lru_cache(maxsize=1)
def get_classifier(model_path: Path = DEFAULT_MODEL_PATH) -> MLClassifier:
    """Return a cached singleton MLClassifier instance."""
    return MLClassifier(model_path=model_path)


def predict_toxicity(text: str) -> dict[str, Any]:
    """Convenience function to predict toxicity using the cached classifier."""
    return get_classifier().predict(text)

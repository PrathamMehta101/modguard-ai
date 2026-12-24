import pytest

from app.services.ml_classifier import (
    TOXICITY_LABELS,
    MLClassifier,
    ModelLoadError,
    get_classifier,
    predict_toxicity,
)


def test_model_loads_with_expected_labels_and_thresholds() -> None:
    classifier = get_classifier()
    assert classifier.labels == TOXICITY_LABELS
    assert set(classifier.thresholds.keys()) == set(TOXICITY_LABELS)
    assert classifier.thresholds["toxic"] == 0.66
    assert classifier.thresholds["severe_toxic"] == 0.82
    assert classifier.thresholds["obscene"] == 0.62
    assert classifier.thresholds["threat"] == 0.68
    assert classifier.thresholds["insult"] == 0.65
    assert classifier.thresholds["identity_hate"] == 0.69


def test_predict_empty_input() -> None:
    result = predict_toxicity("   ")
    assert result["labels"] == []
    assert set(result["scores"].keys()) == set(TOXICITY_LABELS)
    assert all(score == 0.0 for score in result["scores"].values())


def test_predict_harmless_comment() -> None:
    result = predict_toxicity("Great tutorial, thank you so much for explaining this clearly!")
    assert result["labels"] == []
    assert set(result["scores"].keys()) == set(TOXICITY_LABELS)
    assert all(0.0 <= score <= 1.0 for score in result["scores"].values())


def test_predict_toxic_comment() -> None:
    result = predict_toxicity("You are an idiot and this video is complete garbage.")
    assert len(result["labels"]) >= 1
    assert set(result["scores"].keys()) == set(TOXICITY_LABELS)


def test_missing_model_raises_error(tmp_path) -> None:
    with pytest.raises(ModelLoadError):
        MLClassifier(model_path=tmp_path / "nonexistent.joblib")

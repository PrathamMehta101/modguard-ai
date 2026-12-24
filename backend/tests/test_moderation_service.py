from unittest.mock import patch

from app.services.moderation_service import moderate_comment


def test_spam_routed_to_rules_review() -> None:
    result = moderate_comment("Message me for free crypto and guaranteed profit!")
    assert result["moderation_status"] == "review"
    assert result["detection_source"] == "rules"
    assert result["labels"] == ["spam"]


def test_harmless_routed_to_ml_allow() -> None:
    with patch(
        "app.services.moderation_service.predict_toxicity",
        return_value={
            "labels": [],
            "scores": {
                "toxic": 0.05,
                "severe_toxic": 0.01,
                "obscene": 0.02,
                "threat": 0.01,
                "insult": 0.03,
                "identity_hate": 0.01,
            },
        },
    ):
        result = moderate_comment("Great video, thanks!")
    assert result["moderation_status"] == "allow"
    assert result["detection_source"] == "ml"


def test_clearly_toxic_routed_to_ml_review() -> None:
    with patch(
        "app.services.moderation_service.predict_toxicity",
        return_value={
            "labels": ["toxic"],
            "scores": {
                "toxic": 0.92,
                "severe_toxic": 0.1,
                "obscene": 0.2,
                "threat": 0.05,
                "insult": 0.4,
                "identity_hate": 0.02,
            },
        },
    ):
        result = moderate_comment("You are terrible")
    assert result["moderation_status"] == "review"
    assert result["detection_source"] == "ml"


def test_ambiguous_routed_to_llm_fallback() -> None:
    def fake_llm(text: str, ml_result: dict) -> dict:
        return {
            "moderation_status": "allow",
            "labels": [],
            "explanation": "Sarcastic but harmless.",
        }

    with patch(
        "app.services.moderation_service.predict_toxicity",
        return_value={
            "labels": [],
            "scores": {
                "toxic": 0.50,
                "severe_toxic": 0.05,
                "obscene": 0.1,
                "threat": 0.02,
                "insult": 0.2,
                "identity_hate": 0.01,
            },
        },
    ):
        result = moderate_comment("That was a killer joke", llm_fallback=fake_llm)
    assert result["moderation_status"] == "allow"
    assert result["detection_source"] == "llm"


def test_llm_failure_never_approves() -> None:
    def failing_llm(text: str, ml_result: dict) -> dict:
        raise RuntimeError("Groq timeout")

    with patch(
        "app.services.moderation_service.predict_toxicity",
        return_value={
            "labels": [],
            "scores": {
                "toxic": 0.50,
                "severe_toxic": 0.05,
                "obscene": 0.1,
                "threat": 0.02,
                "insult": 0.2,
                "identity_hate": 0.01,
            },
        },
    ):
        result = moderate_comment("Borderline comment", llm_fallback=failing_llm)
    assert result["moderation_status"] == "review"
    assert result["detection_source"] == "llm"

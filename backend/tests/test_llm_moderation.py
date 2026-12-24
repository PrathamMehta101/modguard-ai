from unittest.mock import patch

from app.services.llm_service import LLMModerationOutput
from app.services.moderation_graph import run_llm_moderation


def test_llm_moderation_graph_success() -> None:
    mock_output = LLMModerationOutput(
        labels=["toxic", "insult"],
        decision="review",
        reason="The comment contains a personal insult.",
    )
    with patch(
        "app.services.moderation_graph.analyze_comment_with_groq",
        return_value=mock_output,
    ):
        result = run_llm_moderation("You have no idea what you are talking about.")

    assert result["labels"] == ["toxic", "insult"]
    assert result["decision"] == "review"
    assert result["moderation_status"] == "review"
    assert result["source"] == "llm"


def test_llm_moderation_graph_error_falls_back_to_review() -> None:
    with patch(
        "app.services.moderation_graph.analyze_comment_with_groq",
        side_effect=RuntimeError("Groq rate limit"),
    ):
        result = run_llm_moderation("Ambiguous comment")

    assert result["decision"] == "review"
    assert result["moderation_status"] == "review"
    assert result["source"] == "llm"
    assert "Groq rate limit" in result["reason"]


def test_llm_output_filters_invalid_labels() -> None:
    output = LLMModerationOutput(
        labels=["toxic", "not_a_real_label"],
        decision="review",
        reason="Contains toxic language.",
    )
    assert output.labels == ["toxic"]

from collections.abc import Callable
from typing import Any

from app.core.config import settings
from app.services.ml_classifier import predict_toxicity
from app.services.rules_engine import check_spam

LLMCallable = Callable[[str, dict[str, Any]], dict[str, Any]]


def moderate_comment(
    text: str,
    llm_fallback: LLMCallable | None = None,
) -> dict[str, Any]:
    """Run a comment through the hybrid moderation pipeline (Rules -> ML -> LLM)."""
    # 1. Rules Engine
    spam_result = check_spam(text)
    if spam_result["is_spam"]:
        return {
            "moderation_status": "review",
            "detection_source": "rules",
            "labels": ["spam"],
            "scores": {},
            "explanation": spam_result["reason"] or "Flagged by spam rules engine.",
        }

    # 2. ML Classifier
    ml_result = predict_toxicity(text)
    labels: list[str] = ml_result["labels"]
    scores: dict[str, float] = ml_result["scores"]
    max_score = max(scores.values(), default=0.0)

    # Clearly harmless: no predicted labels and all scores below allow threshold
    if not labels and max_score < settings.ml_allow_max_score:
        return {
            "moderation_status": "allow",
            "detection_source": "ml",
            "labels": [],
            "scores": scores,
            "explanation": "No toxicity detected by ML classifier.",
        }

    # Clearly toxic: high-confidence predicted label or multiple toxic labels
    if labels and (max_score >= settings.ml_review_min_score or len(labels) >= 2):
        return {
            "moderation_status": "review",
            "detection_source": "ml",
            "labels": labels,
            "scores": scores,
            "explanation": f"Flagged by ML classifier for: {', '.join(labels)}.",
        }

    # 3. Ambiguous -> LLM Fallback
    if llm_fallback is not None:
        try:
            llm_result = llm_fallback(text, ml_result)
            return {
                "moderation_status": llm_result.get("moderation_status", "review"),
                "detection_source": "llm",
                "labels": llm_result.get("labels", labels),
                "scores": scores,
                "explanation": llm_result.get("explanation", "Analyzed by LLM fallback."),
            }
        except Exception as exc:
            return {
                "moderation_status": "review",
                "detection_source": "llm",
                "labels": labels,
                "scores": scores,
                "explanation": f"LLM fallback failed ({exc}); routed for human review.",
            }

    return {
        "moderation_status": "review",
        "detection_source": "ml",
        "labels": labels,
        "scores": scores,
        "explanation": "Ambiguous comment routed for human review.",
    }

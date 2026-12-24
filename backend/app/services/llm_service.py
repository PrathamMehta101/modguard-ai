from typing import Literal

from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from pydantic import BaseModel, Field, field_validator

from app.core.config import settings
from app.services.ml_classifier import TOXICITY_LABELS


class LLMModerationOutput(BaseModel):
    """Structured moderation assessment returned by the Groq LLM."""

    labels: list[str] = Field(
        default_factory=list,
        description="Applicable toxicity labels from: toxic, severe_toxic, obscene, threat, insult, identity_hate.",
    )
    decision: Literal["allow", "review"] = Field(
        description="Moderation recommendation: 'allow' if harmless, 'review' if potentially toxic or ambiguous."
    )
    reason: str = Field(
        min_length=3,
        description="Brief explanation for the moderation recommendation.",
    )

    @field_validator("labels")
    @classmethod
    def validate_labels(cls, v: list[str]) -> list[str]:
        valid = set(TOXICITY_LABELS)
        return [label for label in v if label in valid]


MODERATION_PROMPT = ChatPromptTemplate.from_messages(
    [
        (
            "system",
            "You are a content moderation assistant for a YouTube channel. "
            "Analyze the comment and classify it using ONLY these toxicity labels: "
            "toxic, severe_toxic, obscene, threat, insult, identity_hate. "
            "Return an empty list if the comment is harmless. "
            "Recommend 'allow' for harmless comments (including sarcasm/praise) "
            "or 'review' for toxic, abusive, or genuinely ambiguous comments. "
            "Never recommend deleting comments; this is for human review only.",
        ),
        (
            "human",
            "Comment: {comment}\n\n"
            "ML Classifier Context: {ml_context}",
        ),
    ]
)


def analyze_comment_with_groq(text: str, ml_result: dict | None = None) -> LLMModerationOutput:
    """Call Groq via LangChain with structured output to analyze an ambiguous comment."""
    if not settings.groq_api_key:
        raise ValueError("GROQ_API_KEY is not configured.")

    llm = ChatGroq(
        api_key=settings.groq_api_key,
        model=settings.groq_model,
        temperature=0.0,
    )
    structured_llm = llm.with_structured_output(LLMModerationOutput)
    chain = MODERATION_PROMPT | structured_llm

    ml_context = str(ml_result) if ml_result else "None"
    return chain.invoke({"comment": text, "ml_context": ml_context})

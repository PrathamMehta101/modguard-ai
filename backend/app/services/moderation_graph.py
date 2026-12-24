from typing import Any, TypedDict

from langgraph.graph import END, StateGraph

from app.services.llm_service import LLMModerationOutput, analyze_comment_with_groq
from app.services.ml_classifier import TOXICITY_LABELS


class ModerationGraphState(TypedDict, total=False):
    text: str
    ml_result: dict[str, Any] | None
    raw_output: LLMModerationOutput | None
    error: str | None
    result: dict[str, Any]


def _call_llm_node(state: ModerationGraphState) -> ModerationGraphState:
    try:
        output = analyze_comment_with_groq(
            text=state["text"],
            ml_result=state.get("ml_result"),
        )
        return {"raw_output": output, "error": None}
    except Exception as exc:
        return {"raw_output": None, "error": str(exc)}


def _validate_response_node(state: ModerationGraphState) -> ModerationGraphState:
    if state.get("error") or state.get("raw_output") is None:
        reason = state.get("error") or "Empty LLM response"
        return {
            "result": {
                "labels": [],
                "decision": "review",
                "moderation_status": "review",
                "reason": f"LLM fallback failed ({reason}); routed for human review.",
                "explanation": f"LLM fallback failed ({reason}); routed for human review.",
                "source": "llm",
            }
        }

    output = state["raw_output"]
    valid_labels = [lbl for lbl in output.labels if lbl in TOXICITY_LABELS]
    decision = output.decision if output.decision in ("allow", "review") else "review"

    return {
        "result": {
            "labels": valid_labels,
            "decision": decision,
            "moderation_status": decision,
            "reason": output.reason,
            "explanation": output.reason,
            "source": "llm",
        }
    }


def _build_graph():
    graph = StateGraph(ModerationGraphState)
    graph.add_node("call_llm", _call_llm_node)
    graph.add_node("validate_response", _validate_response_node)
    graph.set_entry_point("call_llm")
    graph.add_edge("call_llm", "validate_response")
    graph.add_edge("validate_response", END)
    return graph.compile()


moderation_graph = _build_graph()


def run_llm_moderation(text: str, ml_result: dict[str, Any] | None = None) -> dict[str, Any]:
    """Execute the LangGraph LLM moderation workflow for an ambiguous comment."""
    final_state = moderation_graph.invoke({"text": text, "ml_result": ml_result})
    return final_state["result"]

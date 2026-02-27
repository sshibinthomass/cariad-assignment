"""LangGraph workflow: detect warnings first, then extract only what's needed."""

from typing import Optional

from typing_extensions import TypedDict

from langgraph.graph import END, START, StateGraph

from .models import build_messages, create_openai_structured
from .prompts import DETECT_PROMPT, ITEMS_PROMPT
from .schemas import DetectionResult, MenuItemsResult, ScreenAnalysis


class AnalysisState(TypedDict):
    image_path: str
    image_id: str
    image_base64: str
    system_prompt: str
    openai_detection: Optional[dict]
    openai_items: Optional[dict]
    openai_result: Optional[dict]
    final_result: Optional[dict]


# ── Graph nodes ──────────────────────────────────────────────────────────────


def detect_openai(state: AnalysisState) -> dict:
    """Step 1: detect warning/popup and classify the screen (OpenAI)."""
    try:
        model = create_openai_structured(DetectionResult)
        messages = build_messages(state["system_prompt"], DETECT_PROMPT, state["image_base64"])
        result: DetectionResult = model.invoke(messages)
        return {"openai_detection": result.model_dump()}
    except Exception as e:
        print(f"  [OpenAI] Error: {e}")
        return {"openai_detection": {"error": str(e)}}


def _detected_screen_type(state: AnalysisState) -> Optional[str]:
    """Return detected screen_type from OpenAI detection if available."""
    det = state.get("openai_detection") or {}
    if "error" not in det and det.get("screen_type"):
        return det["screen_type"]
    return None


def route_after_detection(state: AnalysisState) -> str:
    """Routing: if warning_screen -> finish early; else extract items."""
    screen_type = _detected_screen_type(state)
    if screen_type == "warning_screen":
        return "warning"
    return "items"


def route_node(_: AnalysisState) -> dict:
    """No-op node used for deterministic routing point."""
    return {}


def finalize_warning(state: AnalysisState) -> dict:
    """If warning screen, stop after detection and build final ScreenAnalysis output (OpenAI only)."""
    def to_analysis(det: dict) -> dict:
        if not det or "error" in det:
            return {"error": det.get("error", "unknown error")}
        return ScreenAnalysis(
            screen_type="warning_screen",
            beverages=[],
            warnings=det["warnings"],
            popup=None,
            user_actions=det["user_actions"],
            navigation_elements=det["navigation_elements"],
            status_bar=det["status_bar"],
            image_quality_notes=det["image_quality_notes"],
        ).model_dump()

    return {
        "openai_result": to_analysis(state.get("openai_detection") or {}),
    }


def extract_items_openai(state: AnalysisState) -> dict:
    """Step 2: extract beverages for menu screens (OpenAI)."""
    try:
        model = create_openai_structured(MenuItemsResult)
        messages = build_messages(state["system_prompt"], ITEMS_PROMPT, state["image_base64"])
        result: MenuItemsResult = model.invoke(messages)
        return {"openai_items": result.model_dump()}
    except Exception as e:
        print(f"  [OpenAI] Error: {e}")
        return {"openai_items": {"error": str(e)}}


def assemble_menu_results(state: AnalysisState) -> dict:
    """Combine detection (warnings/popup) + item extraction into ScreenAnalysis (OpenAI only)."""
    def merge(det: dict, items: dict) -> dict:
        if (det and "error" in det) or (items and "error" in items):
            return {"error": (det or {}).get("error") or (items or {}).get("error") or "unknown error"}

        screen_type = det["screen_type"]
        popup = det["popup"] if screen_type == "beverage_menu_with_popup" else None

        return ScreenAnalysis(
            screen_type=screen_type,
            beverages=items["beverages"],
            warnings=[],
            popup=popup,
            user_actions=items["user_actions"],
            navigation_elements=items["navigation_elements"],
            status_bar=items["status_bar"],
            image_quality_notes=items["image_quality_notes"],
        ).model_dump()

    return {
        "openai_result": merge(state.get("openai_detection") or {}, state.get("openai_items") or {}),
    }


def build_final_result(state: AnalysisState) -> dict:
    """Build final_result structure based on OpenAI analysis only."""
    openai = state.get("openai_result") or {}
    openai_ok = "error" not in openai

    return {
        "final_result": {
            "image_id": state["image_id"],
            "image_file": state["image_path"],
            "openai_analysis": openai if openai_ok else None,
            "error": openai.get("error") if not openai_ok else None,
        }
    }


# ── Build the graph ──────────────────────────────────────────────────────────


def build_graph():
    builder = StateGraph(AnalysisState)

    builder.add_node("detect_openai", detect_openai)
    builder.add_node("route", route_node)
    builder.add_node("finalize_warning", finalize_warning)
    builder.add_node("extract_items_openai", extract_items_openai)
    builder.add_node("assemble_menu_results", assemble_menu_results)
    builder.add_node("build_final_result", build_final_result)

    # Step 1: detection
    builder.add_edge(START, "detect_openai")
    builder.add_edge("detect_openai", "route")

    # Step 2 routing
    builder.add_conditional_edges(
        "route",
        route_after_detection,
        {
            "warning": "finalize_warning",
            "items": "extract_items_openai",
        },
    )

    # Step 3: items extraction
    builder.add_edge("extract_items_openai", "assemble_menu_results")

    # Step 4: build final result
    builder.add_edge("finalize_warning", "build_final_result")
    builder.add_edge("assemble_menu_results", "build_final_result")

    builder.add_edge("build_final_result", END)

    return builder.compile()

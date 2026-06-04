import sys
from pathlib import Path
from typing import Optional, TypedDict

from dotenv import load_dotenv
from langgraph.graph import END, START, StateGraph

# Allow running as `python agents/workflow.py` from project root
sys.path.insert(0, str(Path(__file__).resolve().parent))

from marketing_copywriter import run as copy_run
from outfit_recommender import run as recommend_run
from schemas import CustomerProfile, OutfitRecommendationResponse

load_dotenv(Path(__file__).resolve().parent.parent / ".env")


class WorkflowState(TypedDict):
    customer_profile: CustomerProfile
    outfit_response: Optional[OutfitRecommendationResponse]
    final_copy: Optional[dict]
    logs: list[str]


def recommend_outfits(state: WorkflowState) -> WorkflowState:
    print("[Workflow] Step 1: OutfitRecommender starting...")
    result = recommend_run(state["customer_profile"])
    print(f"[Workflow] OutfitRecommender done: {len(result.recommendations)} outfits")
    for rec in result.recommendations:
        print(f"  - {rec.outfit_id}: {rec.description} (${rec.price_total})")
    if result.trend_context:
        print(
            f"  Trend context: {result.trend_context.category} — "
            f"{', '.join(result.trend_context.trending_styles[:3])}"
        )
    state["outfit_response"] = result
    state["logs"].append(
        f"OutfitRecommender: {len(result.recommendations)} outfits generated"
    )
    return state


def generate_copy(state: WorkflowState) -> WorkflowState:
    print("[Workflow] Step 2: MarketingCopywriter starting...")
    outfits = state["outfit_response"]
    if outfits is None:
        raise ValueError("outfit_response is required before generate_copy")

    descriptions = [r.description for r in outfits.recommendations]
    keywords = outfits.trend_context.keywords if outfits.trend_context else []
    result = copy_run("StyleSync Collection", keywords, descriptions)
    print(f"[Workflow] MarketingCopywriter done: {result.get('headline', '')}")
    state["final_copy"] = result
    state["logs"].append("MarketingCopywriter: copy generated")
    return state


builder = StateGraph(WorkflowState)
builder.add_node("recommend_outfits", recommend_outfits)
builder.add_node("generate_copy", generate_copy)
builder.add_edge(START, "recommend_outfits")
builder.add_edge("recommend_outfits", "generate_copy")
builder.add_edge("generate_copy", END)
graph = builder.compile()


def run_workflow(profile: CustomerProfile) -> WorkflowState:
    initial: WorkflowState = {
        "customer_profile": profile,
        "outfit_response": None,
        "final_copy": None,
        "logs": [],
    }
    return graph.invoke(initial)


if __name__ == "__main__":
    test_profile = CustomerProfile(
        age=28, style_preference="minimalist", occasion="casual"
    )
    result = run_workflow(test_profile)
    print("\n--- FINAL RESULT ---")
    print("Logs:", result["logs"])
    print("Copy:", result["final_copy"])

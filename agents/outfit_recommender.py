import json
import os
from typing import Optional, Tuple

import httpx
from dotenv import load_dotenv
from langchain_core.messages import ToolMessage
from langchain_core.tools import StructuredTool
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel

from inventory_manager import run as inventory_run
from schemas import (
    CustomerProfile,
    InventoryResult,
    OutfitRecommendation,
    OutfitRecommendationResponse,
    SKUItem,
    TrendResult,
)
from trend_analyst import run as trend_run

load_dotenv()

llm = ChatOllama(
    model="gpt-oss:120b",
    base_url="https://ollama.com",
    default_headers={"Authorization": f"Bearer {os.environ.get('OLLAMA_API_KEY', '')}"},
)

_trend_cache: Optional[TrendResult] = None
_inventory_cache: Optional[InventoryResult] = None


def _fetch_trends(category: str) -> TrendResult:
    trend_url = os.environ.get("TREND_ANALYST_URL")
    if trend_url:
        endpoint = f"{trend_url.rstrip('/')}/invoke"
        print(f"[OutfitRecommender] HTTP POST {endpoint} category={category}")
        response = httpx.post(endpoint, json={"category": category}, timeout=120.0)
        response.raise_for_status()
        return TrendResult.model_validate(response.json())
    return trend_run(category)


def _fetch_inventory(style: str) -> InventoryResult:
    inventory_url = os.environ.get("INVENTORY_URL")
    if inventory_url:
        endpoint = f"{inventory_url.rstrip('/')}/invoke"
        print(f"[OutfitRecommender] HTTP POST {endpoint} style={style}")
        response = httpx.post(endpoint, json={"style": style}, timeout=120.0)
        response.raise_for_status()
        return InventoryResult.model_validate(response.json())
    return inventory_run(style)


def _call_trend_analyst(category: str) -> dict:
    global _trend_cache
    print(f"[OutfitRecommender] call_trend_analyst tool invoked with: {category}")
    _trend_cache = _fetch_trends(category)
    print(f"[OutfitRecommender] call_trend_analyst returned trends for: {category}")
    return _trend_cache.model_dump()


def _call_inventory_manager(style: str) -> dict:
    global _inventory_cache
    print(f"[OutfitRecommender] call_inventory_manager tool invoked with: {style}")
    _inventory_cache = _fetch_inventory(style)
    print(f"[OutfitRecommender] call_inventory_manager returned {len(_inventory_cache.skus)} SKUs")
    return _inventory_cache.model_dump()


class TrendAnalystToolInput(BaseModel):
    category: str


class InventoryManagerToolInput(BaseModel):
    style: str


trend_analyst_tool = StructuredTool.from_function(
    func=_call_trend_analyst,
    name="call_trend_analyst",
    description="Call the TrendAnalyst agent to get trending styles, colors, and keywords",
    args_schema=TrendAnalystToolInput,
)

inventory_manager_tool = StructuredTool.from_function(
    func=_call_inventory_manager,
    name="call_inventory_manager",
    description="Call the InventoryManager agent to look up available SKUs and stock",
    args_schema=InventoryManagerToolInput,
)

SYSTEM_PROMPT = """You are the lead stylist at StyleSync AI.
Given a customer profile, orchestrate outfit recommendations by:
1. Calling call_trend_analyst with a category based on their style preference and occasion
2. Calling call_inventory_manager with their style preference
3. Combining trend and inventory data into 3 cohesive outfit recommendations

Always call both tools before making recommendations."""

agent = create_react_agent(
    llm, [trend_analyst_tool, inventory_manager_tool], prompt=SYSTEM_PROMPT
)


def _extract_tool_results(messages: list) -> Tuple[Optional[TrendResult], Optional[InventoryResult]]:
    trend: Optional[TrendResult] = None
    inventory: Optional[InventoryResult] = None

    for msg in messages:
        if not isinstance(msg, ToolMessage):
            continue
        try:
            data = json.loads(msg.content) if isinstance(msg.content, str) else msg.content
        except json.JSONDecodeError:
            continue

        if msg.name == "call_trend_analyst":
            trend = TrendResult.model_validate(data)
        elif msg.name == "call_inventory_manager":
            inventory = InventoryResult(
                style=data["style"],
                skus=[SKUItem.model_validate(s) for s in data["skus"]],
            )

    return trend, inventory


def _build_outfits(
    profile: CustomerProfile,
    trend: TrendResult,
    inventory: InventoryResult,
) -> list[OutfitRecommendation]:
    skus = inventory.skus
    if len(skus) < 2:
        return [
            OutfitRecommendation(
                outfit_id="OUT-001",
                items=[s.sku_id for s in skus],
                description=f"A curated {profile.style_preference} look for {profile.occasion}",
                price_total=round(sum(s.price for s in skus), 2),
            )
        ]

    outfits: list[OutfitRecommendation] = []
    style_hint = trend.trending_styles[0] if trend.trending_styles else profile.style_preference
    color_hint = trend.colors[0] if trend.colors else "neutral"

    combos = [
        (0, 1, f"Effortless {profile.occasion} {style_hint} ensemble in {color_hint}"),
        (1, 2, f"Modern {profile.style_preference} layering for {profile.occasion}"),
        (0, 2, f"Statement {style_hint} look with {profile.style_preference} edge"),
    ]

    for idx, (a, b, desc) in enumerate(combos, start=1):
        if a < len(skus) and b < len(skus):
            selected = [skus[a], skus[b]]
            if len(skus) > 3 and idx == 1:
                selected.append(skus[3])
            outfits.append(
                OutfitRecommendation(
                    outfit_id=f"OUT-{idx:03d}",
                    items=[s.sku_id for s in selected],
                    description=desc,
                    price_total=round(sum(s.price for s in selected), 2),
                )
            )

    while len(outfits) < 3 and len(skus) >= 2:
        outfits.append(
            OutfitRecommendation(
                outfit_id=f"OUT-{len(outfits) + 1:03d}",
                items=[skus[0].sku_id, skus[-1].sku_id],
                description=f"Versatile {profile.style_preference} capsule for {profile.occasion}",
                price_total=round(skus[0].price + skus[-1].price, 2),
            )
        )

    return outfits[:3]


def run(profile: CustomerProfile) -> OutfitRecommendationResponse:
    global _trend_cache, _inventory_cache
    _trend_cache = None
    _inventory_cache = None

    print(f"[OutfitRecommender] run() called with profile: {profile.model_dump()}")
    trend_category = profile.style_preference.lower().strip()

    if not os.environ.get("OLLAMA_API_KEY") or os.environ.get("OLLAMA_API_KEY") == "your_key_here":
        trend = _fetch_trends(trend_category)
        inventory = _fetch_inventory(profile.style_preference)
        recommendations = _build_outfits(profile, trend, inventory)
        response = OutfitRecommendationResponse(
            customer_profile=profile,
            recommendations=recommendations,
            trend_context=trend,
        )
        print(f"[OutfitRecommender] final output (no API key): {len(response.recommendations)} outfits")
        return response

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": (
                        f"Recommend 3 outfits for customer: age {profile.age}, "
                        f"style {profile.style_preference}, occasion {profile.occasion}. "
                        f"Use category '{trend_category}' for trend lookup."
                    ),
                }
            ]
        }
    )
    print(f"[OutfitRecommender] agent response: {result['messages'][-1].content}")

    trend, inventory = _extract_tool_results(result["messages"])

    if trend is None:
        trend = _trend_cache or _fetch_trends(trend_category)
    if inventory is None:
        inventory = _inventory_cache or _fetch_inventory(profile.style_preference)

    recommendations = _build_outfits(profile, trend, inventory)
    response = OutfitRecommendationResponse(
        customer_profile=profile,
        recommendations=recommendations,
        trend_context=trend,
    )
    print(f"[OutfitRecommender] final output: {len(response.recommendations)} outfits")
    return response


if __name__ == "__main__":
    test_profile = CustomerProfile(
        age=28, style_preference="minimalist", occasion="casual"
    )
    output = run(test_profile)
    print(f"\n--- Smoke test result ---\n{output.model_dump_json(indent=2)}")

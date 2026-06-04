import json
import os
from typing import Optional

from dotenv import load_dotenv
from langchain_core.messages import ToolMessage
from langchain_core.tools import StructuredTool
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel

from mock_data import DEFAULT_INVENTORY, INVENTORY_DB
from schemas import InventoryResult, SKUItem

load_dotenv()

llm = ChatOllama(
    model="gpt-oss:120b",
    base_url="https://ollama.com",
    default_headers={"Authorization": f"Bearer {os.environ.get('OLLAMA_API_KEY', '')}"},
)


class InventoryLookupInput(BaseModel):
    style: str


def mock_inventory_lookup(style: str) -> dict:
    print(f"[InventoryManager] mock_inventory_lookup called with: {style}")
    key = style.lower().strip()
    items = INVENTORY_DB.get(key, DEFAULT_INVENTORY)
    result = {"style": style, "skus": items}
    print(f"[InventoryManager] mock_inventory_lookup result: {len(items)} SKUs found")
    return result


inventory_tool = StructuredTool.from_function(
    func=mock_inventory_lookup,
    name="mock_inventory_lookup",
    description="Look up available SKUs, prices, and stock levels for a fashion style",
    args_schema=InventoryLookupInput,
)

SYSTEM_PROMPT = """You are an inventory manager for StyleSync AI.
Given a style category, use mock_inventory_lookup to find available SKUs,
prices, and stock levels. Report inventory status clearly."""

agent = create_react_agent(llm, [inventory_tool], prompt=SYSTEM_PROMPT)


def _extract_tool_result(messages: list, tool_name: str) -> Optional[dict]:
    for msg in messages:
        if isinstance(msg, ToolMessage) and msg.name == tool_name:
            content = msg.content
            if isinstance(content, str):
                try:
                    return json.loads(content)
                except json.JSONDecodeError:
                    return {"raw": content}
            if isinstance(content, dict):
                return content
    return None


def run(style: str) -> InventoryResult:
    print(f"[InventoryManager] run() called with style: {style}")

    if not os.environ.get("OLLAMA_API_KEY"):
        fallback = mock_inventory_lookup(style)
        inventory = InventoryResult(
            style=fallback["style"],
            skus=[SKUItem.model_validate(s) for s in fallback["skus"]],
        )
        print(f"[InventoryManager] final output (no API key, mock): {inventory}")
        return inventory

    result = agent.invoke(
        {"messages": [{"role": "user", "content": f"Look up inventory for style: {style}"}]}
    )
    print(f"[InventoryManager] agent response: {result['messages'][-1].content}")

    tool_data = _extract_tool_result(result["messages"], "mock_inventory_lookup")
    if tool_data:
        skus = [SKUItem(**sku) for sku in tool_data.get("skus", [])]
        inventory = InventoryResult(style=tool_data.get("style", style), skus=skus)
        print(f"[InventoryManager] final output (from tool): {inventory.model_dump()}")
        return inventory

    fallback = mock_inventory_lookup(style)
    skus = [SKUItem(**sku) for sku in fallback["skus"]]
    inventory = InventoryResult(style=fallback["style"], skus=skus)
    print(f"[InventoryManager] final output (fallback): {inventory.model_dump()}")
    return inventory


if __name__ == "__main__":
    output = run("minimalist")
    print(f"\n--- Smoke test result ---\n{output.model_dump_json(indent=2)}")

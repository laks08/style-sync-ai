import json
import os
from typing import Optional

from dotenv import load_dotenv
from langchain_core.messages import ToolMessage
from langchain_core.tools import StructuredTool
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel

from mock_data import DEFAULT_TRENDS, TRENDS_DB
from schemas import TrendResult

load_dotenv()

llm = ChatOllama(
    model="gpt-oss:120b",
    base_url="https://ollama.com",
    default_headers={"Authorization": f"Bearer {os.environ.get('OLLAMA_API_KEY', '')}"},
)


class TrendSearchInput(BaseModel):
    category: str


def mock_trend_search(category: str) -> dict:
    print(f"[TrendAnalyst] mock_trend_search called with: {category}")
    key = category.lower().strip()
    data = TRENDS_DB.get(key, DEFAULT_TRENDS)
    result = {
        "category": category,
        "trending_styles": data["trending_styles"],
        "colors": data["colors"],
        "keywords": data["keywords"],
    }
    print(f"[TrendAnalyst] mock_trend_search result: {result}")
    return result


trend_tool = StructuredTool.from_function(
    func=mock_trend_search,
    name="mock_trend_search",
    description="Search for trending styles, colors, and keywords for a fashion category",
    args_schema=TrendSearchInput,
)

SYSTEM_PROMPT = """You are a fashion trend analyst for StyleSync AI.
Given a product category, use mock_trend_search to identify trending styles,
colors, and keywords. Summarize findings clearly for the merchandising team."""

agent = create_react_agent(llm, [trend_tool], prompt=SYSTEM_PROMPT)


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


def run(category: str) -> TrendResult:
    print(f"[TrendAnalyst] run() called with category: {category}")

    if not os.environ.get("OLLAMA_API_KEY"):
        trend = TrendResult.model_validate(mock_trend_search(category))
        print(f"[TrendAnalyst] final output (no API key, mock): {trend}")
        return trend

    result = agent.invoke(
        {"messages": [{"role": "user", "content": f"Get trends for: {category}"}]}
    )
    print(f"[TrendAnalyst] agent response: {result['messages'][-1].content}")

    tool_data = _extract_tool_result(result["messages"], "mock_trend_search")
    if tool_data:
        trend = TrendResult(
            category=tool_data.get("category", category),
            trending_styles=tool_data.get("trending_styles", []),
            colors=tool_data.get("colors", []),
            keywords=tool_data.get("keywords", []),
        )
        print(f"[TrendAnalyst] final output (from tool): {trend.model_dump()}")
        return trend

    fallback = mock_trend_search(category)
    trend = TrendResult(**fallback)
    print(f"[TrendAnalyst] final output (fallback): {trend.model_dump()}")
    return trend


if __name__ == "__main__":
    output = run("minimalist")
    print(f"\n--- Smoke test result ---\n{output.model_dump_json(indent=2)}")

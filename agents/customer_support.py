import json
import os
from typing import Optional

from dotenv import load_dotenv
from langchain_core.messages import ToolMessage
from langchain_core.tools import StructuredTool
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent
from pydantic import BaseModel

from mock_data import ORDERS_DB
from schemas import OrderInfo

load_dotenv()

llm = ChatOllama(
    model="gpt-oss:120b",
    base_url="https://ollama.com",
    default_headers={"Authorization": f"Bearer {os.environ.get('OLLAMA_API_KEY', '')}"},
)


class OrderLookupInput(BaseModel):
    order_id: str


def mock_order_lookup(order_id: str) -> dict:
    print(f"[CustomerSupport] mock_order_lookup called with: {order_id}")
    key = order_id.upper().strip()
    data = ORDERS_DB.get(
        key,
        {
            "status": "processing",
            "items": ["StyleSync order item"],
            "return_eligible": False,
            "estimated_delivery": "2026-06-15",
        },
    )
    result = {"order_id": key, **data}
    print(f"[CustomerSupport] mock_order_lookup result: status={result['status']}")
    return result


order_tool = StructuredTool.from_function(
    func=mock_order_lookup,
    name="mock_order_lookup",
    description="Look up order status, items, return eligibility, and delivery estimate by order ID",
    args_schema=OrderLookupInput,
)

SYSTEM_PROMPT = """You are a customer support agent for StyleSync AI.
Help customers with order inquiries. Always use mock_order_lookup to fetch
order details before responding. Be empathetic, clear, and professional."""

agent = create_react_agent(llm, [order_tool], prompt=SYSTEM_PROMPT)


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


def _format_order_response(query: str, order: OrderInfo) -> str:
    delivery = order.estimated_delivery or "not available"
    items = ", ".join(order.items) if order.items else "no items on file"
    return (
        f"Thank you for reaching out about order {order.order_id}. "
        f"Status: {order.status}. Items: {items}. "
        f"Estimated delivery: {delivery}. "
        f"Return eligible: {'yes' if order.return_eligible else 'no'}. "
        f"Regarding your question — {query}"
    )


def run(query: str, order_id: str) -> str:
    print(f"[CustomerSupport] run() called with query='{query}', order_id={order_id}")

    if not os.environ.get("OLLAMA_API_KEY"):
        order = OrderInfo.model_validate(mock_order_lookup(order_id))
        response = _format_order_response(query, order)
        print(f"[CustomerSupport] final output (no API key): {response}")
        return response

    result = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": f"Customer query: {query}\nOrder ID: {order_id}",
                }
            ]
        }
    )
    response_text = result["messages"][-1].content
    print(f"[CustomerSupport] agent response: {response_text}")

    tool_data = _extract_tool_result(result["messages"], "mock_order_lookup")
    if tool_data:
        order = OrderInfo.model_validate(tool_data)
        print(f"[CustomerSupport] final output (from tool): {order.model_dump()}")
        return response_text

    fallback = OrderInfo.model_validate(mock_order_lookup(order_id))
    response = _format_order_response(query, fallback)
    print(f"[CustomerSupport] final output (fallback): {response}")
    return response


if __name__ == "__main__":
    output = run("Where is my order?", "ORD-1001")
    print(f"\n--- Smoke test result ---\n{output}")

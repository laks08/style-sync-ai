import json
import os
import re
from typing import List, Optional

from dotenv import load_dotenv
from langchain_ollama import ChatOllama
from langgraph.prebuilt import create_react_agent

load_dotenv()

llm = ChatOllama(
    model="gpt-oss:120b",
    base_url="https://ollama.com",
    default_headers={"Authorization": f"Bearer {os.environ.get('OLLAMA_API_KEY', '')}"},
)

SYSTEM_PROMPT = """You are a marketing copywriter for StyleSync AI.
Write compelling e-commerce marketing copy for fashion collections.
Return your response as JSON with exactly these keys:
- headline: a catchy headline (max 10 words)
- body: 2-3 sentences of persuasive body copy
- CTA: a call-to-action button label (max 5 words)

Output ONLY valid JSON, no markdown fences."""

agent = create_react_agent(llm, [], prompt=SYSTEM_PROMPT)


def _build_fallback_copy(
    collection_name: str, keywords: list[str], descriptions: list[str]
) -> dict:
    keyword_str = ", ".join(keywords[:3]) if keywords else "curated style"
    desc_hint = descriptions[0][:100] if descriptions else "handpicked looks"
    return {
        "headline": f"Discover {collection_name}",
        "body": (
            f"Elevate your wardrobe with our {collection_name} — featuring {keyword_str}. "
            f"{desc_hint}."
        ),
        "CTA": "Shop Now",
    }


def _parse_copy(text: str, collection_name: str, keywords: list[str], descriptions: list[str]) -> dict:
    cleaned = text.strip()
    if cleaned.startswith("```"):
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned)
        cleaned = re.sub(r"\s*```$", "", cleaned)

    try:
        parsed = json.loads(cleaned)
        headline = parsed.get("headline") or parsed.get("Headline")
        body = parsed.get("body") or parsed.get("Body")
        cta = parsed.get("CTA") or parsed.get("cta") or parsed.get("Cta")
        if headline and body and cta:
            return {"headline": str(headline), "body": str(body), "CTA": str(cta)}
    except json.JSONDecodeError:
        pass

    return _build_fallback_copy(collection_name, keywords, descriptions)


def run(
    collection_name: str,
    keywords: list[str],
    descriptions: Optional[List[str]] = None,
) -> dict:
    outfit_descriptions = descriptions or []
    print(f"[MarketingCopywriter] run() called with collection: {collection_name}")

    if not os.environ.get("OLLAMA_API_KEY"):
        copy = _build_fallback_copy(collection_name, keywords, outfit_descriptions)
        print(f"[MarketingCopywriter] final output (no API key): {copy}")
        return copy

    desc_text = ""
    if outfit_descriptions:
        desc_text = "\nOutfit descriptions:\n" + "\n".join(
            f"- {d}" for d in outfit_descriptions
        )

    prompt = (
        f"Write marketing copy for collection: {collection_name}\n"
        f"Keywords: {', '.join(keywords) if keywords else 'fashion, style, trend'}"
        f"{desc_text}"
    )

    result = agent.invoke({"messages": [{"role": "user", "content": prompt}]})
    response_text = result["messages"][-1].content
    print(f"[MarketingCopywriter] agent response: {response_text}")

    copy = _parse_copy(response_text, collection_name, keywords, outfit_descriptions)
    print(f"[MarketingCopywriter] final output: {copy}")
    return copy


if __name__ == "__main__":
    output = run(
        "StyleSync Collection",
        ["minimalist", "capsule wardrobe", "timeless"],
        ["Effortless casual ensemble in ivory", "Modern layering for weekend brunch"],
    )
    print(f"\n--- Smoke test result ---\n{json.dumps(output, indent=2)}")

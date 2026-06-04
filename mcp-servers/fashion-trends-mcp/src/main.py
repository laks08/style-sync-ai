"""Fashion Trends MCP Server for StyleSync AI."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mcp.server.fastmcp import FastMCP

from mock_data import DEFAULT_TRENDS, SEASON_COLORS, TRENDS_DB

mcp = FastMCP("fashion-trends-mcp")


@mcp.tool()
async def get_trends(category: str) -> dict:
    """Get trending styles, colors, and keywords for a fashion category."""
    key = category.lower().strip()
    data = TRENDS_DB.get(key, DEFAULT_TRENDS)
    return {
        "category": category,
        "trending_styles": data["trending_styles"],
        "colors": data["colors"],
        "keywords": data["keywords"],
    }


@mcp.tool()
async def get_trending_colors(season: str) -> dict:
    """Get top trending colors for a season (spring, summer, fall, winter)."""
    return {
        "season": season,
        "colors": SEASON_COLORS.get(season.lower(), ["black", "white", "grey"]),
    }


@mcp.tool()
async def get_top_styles(category: str, limit: int = 5) -> dict:
    """Get top style names for a fashion category."""
    key = category.lower().strip()
    data = TRENDS_DB.get(key, DEFAULT_TRENDS)
    styles = data["trending_styles"][:limit]
    return {"category": category, "top_styles": styles, "count": len(styles)}


if __name__ == "__main__":
    mcp.run()

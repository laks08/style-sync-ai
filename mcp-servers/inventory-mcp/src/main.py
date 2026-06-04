"""Inventory MCP Server for StyleSync AI."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from mcp.server.fastmcp import FastMCP

from mock_data import DEFAULT_INVENTORY, INVENTORY_DB, SKU_INDEX

mcp = FastMCP("inventory-mcp")


@mcp.tool()
async def lookup_sku(sku_id: str) -> dict:
    """Look up product details by SKU ID."""
    key = sku_id.upper().strip()
    item = SKU_INDEX.get(key)
    if item:
        return {"found": True, "sku": item}
    return {"found": False, "sku_id": key, "message": "SKU not found"}


@mcp.tool()
async def check_stock(sku_id: str) -> dict:
    """Check stock level for a SKU."""
    key = sku_id.upper().strip()
    item = SKU_INDEX.get(key)
    if not item:
        return {"sku_id": key, "found": False, "stock_level": 0, "in_stock": False}
    level = item["stock_level"]
    return {
        "sku_id": key,
        "found": True,
        "stock_level": level,
        "in_stock": level > 0,
        "name": item["name"],
    }


@mcp.tool()
async def get_price(sku_id: str) -> dict:
    """Get price for a SKU."""
    key = sku_id.upper().strip()
    item = SKU_INDEX.get(key)
    if not item:
        return {"sku_id": key, "found": False, "price": None}
    return {
        "sku_id": key,
        "found": True,
        "price": item["price"],
        "name": item["name"],
        "currency": "USD",
    }


@mcp.tool()
async def list_by_style(style: str) -> dict:
    """List all SKUs available for a fashion style."""
    key = style.lower().strip()
    items = INVENTORY_DB.get(key, DEFAULT_INVENTORY)
    return {"style": style, "skus": items, "count": len(items)}


if __name__ == "__main__":
    mcp.run()

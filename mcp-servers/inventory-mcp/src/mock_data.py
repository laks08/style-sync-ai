"""Mock inventory data for MCP tools."""

INVENTORY_DB: dict[str, list[dict]] = {
    "minimalist": [
        {"sku_id": "SS-MIN-001", "name": "Tailored Wool Blazer", "price": 189.99, "stock_level": 42, "category": "outerwear"},
        {"sku_id": "SS-MIN-002", "name": "Straight-Leg Cotton Trousers", "price": 79.99, "stock_level": 88, "category": "bottoms"},
        {"sku_id": "SS-MIN-003", "name": "Organic Cotton Crew Tee", "price": 34.99, "stock_level": 156, "category": "tops"},
        {"sku_id": "SS-MIN-004", "name": "Silk Slip Dress", "price": 129.99, "stock_level": 23, "category": "dresses"},
        {"sku_id": "SS-MIN-005", "name": "Cashmere Overcoat", "price": 349.99, "stock_level": 12, "category": "outerwear"},
    ],
    "streetwear": [
        {"sku_id": "SS-STR-001", "name": "Oversized Fleece Hoodie", "price": 89.99, "stock_level": 67, "category": "tops"},
        {"sku_id": "SS-STR-002", "name": "Utility Cargo Pants", "price": 74.99, "stock_level": 45, "category": "bottoms"},
        {"sku_id": "SS-STR-003", "name": "Vintage Wash Graphic Tee", "price": 39.99, "stock_level": 112, "category": "tops"},
        {"sku_id": "SS-STR-004", "name": "Chunky Platform Sneakers", "price": 119.99, "stock_level": 34, "category": "footwear"},
        {"sku_id": "SS-STR-005", "name": "Nylon Bomber Jacket", "price": 149.99, "stock_level": 28, "category": "outerwear"},
    ],
    "bohemian": [
        {"sku_id": "SS-BOH-001", "name": "Hand-Crochet Crop Top", "price": 64.99, "stock_level": 31, "category": "tops"},
        {"sku_id": "SS-BOH-002", "name": "Tiered Maxi Skirt", "price": 89.99, "stock_level": 19, "category": "bottoms"},
        {"sku_id": "SS-BOH-003", "name": "Fringe Suede Vest", "price": 109.99, "stock_level": 14, "category": "outerwear"},
        {"sku_id": "SS-BOH-004", "name": "Wide-Leg Linen Pants", "price": 79.99, "stock_level": 52, "category": "bottoms"},
        {"sku_id": "SS-BOH-005", "name": "Embroidered Peasant Blouse", "price": 69.99, "stock_level": 38, "category": "tops"},
    ],
    "formal wear": [
        {"sku_id": "SS-FRM-001", "name": "Double-Breasted Suit Jacket", "price": 299.99, "stock_level": 18, "category": "outerwear"},
        {"sku_id": "SS-FRM-002", "name": "Satin Evening Midi Dress", "price": 249.99, "stock_level": 11, "category": "dresses"},
        {"sku_id": "SS-FRM-003", "name": "Pleated Dress Trousers", "price": 129.99, "stock_level": 27, "category": "bottoms"},
        {"sku_id": "SS-FRM-004", "name": "Silk Pocket Square Blouse", "price": 159.99, "stock_level": 22, "category": "tops"},
        {"sku_id": "SS-FRM-005", "name": "Patent Leather Pumps", "price": 179.99, "stock_level": 16, "category": "footwear"},
    ],
    "summer dresses": [
        {"sku_id": "SS-SUM-001", "name": "Floral Linen Midi Dress", "price": 98.99, "stock_level": 44, "category": "dresses"},
        {"sku_id": "SS-SUM-002", "name": "Wrap Front Sundress", "price": 72.99, "stock_level": 61, "category": "dresses"},
        {"sku_id": "SS-SUM-003", "name": "Smock Dress with Pockets", "price": 64.99, "stock_level": 73, "category": "dresses"},
        {"sku_id": "SS-SUM-004", "name": "Tiered Maxi Dress", "price": 114.99, "stock_level": 29, "category": "dresses"},
        {"sku_id": "SS-SUM-005", "name": "Straw Crossbody Bag", "price": 49.99, "stock_level": 95, "category": "accessories"},
    ],
}

DEFAULT_INVENTORY = [
    {"sku_id": "SS-GEN-001", "name": "Classic Fit Oxford Shirt", "price": 59.99, "stock_level": 100, "category": "tops"},
    {"sku_id": "SS-GEN-002", "name": "Slim Chino Pants", "price": 69.99, "stock_level": 85, "category": "bottoms"},
    {"sku_id": "SS-GEN-003", "name": "Leather Belt", "price": 44.99, "stock_level": 120, "category": "accessories"},
]

SKU_INDEX: dict[str, dict] = {}
for style_items in INVENTORY_DB.values():
    for item in style_items:
        SKU_INDEX[item["sku_id"]] = item
for item in DEFAULT_INVENTORY:
    SKU_INDEX[item["sku_id"]] = item

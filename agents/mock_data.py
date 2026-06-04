"""Shared mock data for StyleSync AI agents and MCP servers."""

TRENDS_DB: dict[str, dict] = {
    "summer dresses": {
        "trending_styles": ["floral midi", "linen shift", "wrap dress", "smock dress", "tiered maxi"],
        "colors": ["butter yellow", "sage green", "terracotta", "dusty rose", "ocean blue"],
        "keywords": ["breezy", "feminine", "resort-wear", "sustainable", "relaxed-fit"],
    },
    "streetwear": {
        "trending_styles": ["oversized hoodie", "cargo pants", "graphic tee", "chunky sneakers", "bomber jacket"],
        "colors": ["off-white", "forest green", "washed black", "cobalt blue", "heather grey"],
        "keywords": ["urban", "drop-shoulder", "Y2K", "vintage-wash", "unisex"],
    },
    "minimalist": {
        "trending_styles": ["tailored blazer", "straight-leg trousers", "crew-neck tee", "slip dress", "monochrome coat"],
        "colors": ["ivory", "charcoal", "camel", "soft black", "stone grey"],
        "keywords": ["capsule wardrobe", "clean lines", "neutral palette", "timeless", "elevated basics"],
    },
    "bohemian": {
        "trending_styles": ["crochet top", "maxi skirt", "fringe vest", "wide-leg pants", "peasant blouse"],
        "colors": ["burnt orange", "mustard", "deep teal", "cream", "rust red"],
        "keywords": ["free-spirited", "artisan", "layered textures", "festival", "handcrafted"],
    },
    "formal wear": {
        "trending_styles": ["double-breasted suit", "satin midi dress", "tuxedo blazer", "pleated trousers", "evening gown"],
        "colors": ["midnight navy", "champagne gold", "burgundy", "slate grey", "classic black"],
        "keywords": ["black-tie", "tailored fit", "luxury fabric", "evening elegance", "refined"],
    },
    "beach vacation": {
        "trending_styles": ["linen shorts", "cover-up kaftan", "straw hat set", "crochet bikini", "resort shirt"],
        "colors": ["coral", "turquoise", "sand beige", "sunset orange", "seafoam"],
        "keywords": ["resort", "vacation-ready", "lightweight", "UV protection", "coastal chic"],
    },
}

DEFAULT_TRENDS = {
    "trending_styles": ["classic fit", "contemporary cut", "modern silhouette"],
    "colors": ["navy", "white", "camel"],
    "keywords": ["versatile", "timeless", "everyday"],
}

SEASON_COLORS: dict[str, list[str]] = {
    "spring": ["lavender", "mint", "peach", "sky blue", "lemon"],
    "summer": ["coral", "turquoise", "sunflower", "watermelon", "sand"],
    "fall": ["rust", "burgundy", "olive", "mustard", "chocolate"],
    "winter": ["midnight blue", "ivory", "forest green", "deep red", "charcoal"],
}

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

ORDERS_DB: dict[str, dict] = {
    "ORD-1001": {
        "status": "shipped",
        "items": ["SS-MIN-001 Tailored Wool Blazer", "SS-MIN-002 Straight-Leg Cotton Trousers"],
        "return_eligible": True,
        "estimated_delivery": "2026-06-03",
    },
    "ORD-1002": {
        "status": "processing",
        "items": ["SS-STR-004 Chunky Platform Sneakers"],
        "return_eligible": False,
        "estimated_delivery": "2026-06-08",
    },
    "ORD-1003": {
        "status": "delivered",
        "items": ["SS-BOH-002 Tiered Maxi Skirt", "SS-BOH-001 Hand-Crochet Crop Top"],
        "return_eligible": True,
        "estimated_delivery": "2026-05-20",
    },
    "ORD-1004": {
        "status": "cancelled",
        "items": ["SS-FRM-002 Satin Evening Midi Dress"],
        "return_eligible": False,
        "estimated_delivery": None,
    },
    "ORD-1005": {
        "status": "shipped",
        "items": ["SS-SUM-001 Floral Linen Midi Dress", "SS-SUM-005 Straw Crossbody Bag"],
        "return_eligible": True,
        "estimated_delivery": "2026-06-01",
    },
}

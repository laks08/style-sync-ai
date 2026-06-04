"""Mock fashion trend data for MCP tools."""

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

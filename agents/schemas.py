from typing import Optional

from pydantic import BaseModel


class CustomerProfile(BaseModel):
    age: int
    style_preference: str  # e.g. "bohemian", "minimalist", "streetwear"
    occasion: str  # e.g. "casual", "formal", "beach vacation"


class TrendResult(BaseModel):
    category: str
    trending_styles: list[str]
    colors: list[str]
    keywords: list[str]


class SKUItem(BaseModel):
    sku_id: str
    name: str
    price: float
    stock_level: int
    category: str


class InventoryResult(BaseModel):
    style: str
    skus: list[SKUItem]


class OutfitRecommendation(BaseModel):
    outfit_id: str
    items: list[str]  # list of SKU IDs
    description: str
    price_total: float


class OutfitRecommendationResponse(BaseModel):
    customer_profile: CustomerProfile
    recommendations: list[OutfitRecommendation]
    trend_context: Optional[TrendResult] = None


class OrderInfo(BaseModel):
    order_id: str
    status: str  # "processing", "shipped", "delivered", "cancelled"
    items: list[str]
    return_eligible: bool
    estimated_delivery: Optional[str] = None

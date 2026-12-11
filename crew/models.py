from typing import List
from pydantic import BaseModel, Field


class PlatformOption(BaseModel):
    platform: str = Field(..., description="Amazon, Flipkart, Myntra, or Ajio")
    product_name: str
    price_inr: int
    rating: float
    delivery_days: int
    return_policy: str
    cod_available: bool
    buy_url: str


class ShoppingAnalysisReport(BaseModel):
    options: List[PlatformOption]
    best_platform: str
    best_product_name: str
    best_price_inr: int
    best_buy_url: str
    why_best_simple_english: str = Field(
        ..., description="2-3 warm, jargon-free sentences explaining why this is best for a senior citizen."
    )
    payment_guide_steps: List[str] = Field(
        ..., description="4-5 simple, numbered steps to complete payment safely (highlighting COD or UPI)."
    )
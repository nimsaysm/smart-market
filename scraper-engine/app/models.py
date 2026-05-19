from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class MarketTarget(BaseModel):
    """A market and the Instagram accounts that publish its promotions."""
    market_id: str = Field(..., example="atacadao")
    instagram_users: List[str] = Field(..., example=["atacadao", "atacadaobrasil"])

class PromotionItem(BaseModel):
    """Represents a single grocery deal found during scraping."""
    market_name: str = Field(..., example="Atacadão")
    product_name: str = Field(..., example="Arroz 5kg")
    price: float = Field(..., example=25.90)
    image_url: Optional[str] = None
    extracted_at: datetime = Field(default_factory=datetime.now)

class ScrapeRequest(BaseModel):
    """Input schema for the scrape trigger endpoint."""
    markets: List[MarketTarget] = Field(..., example=[
        {"market_id": "atacadao", "instagram_users": ["atacadao", "atacadaobrasil"]},
        {"market_id": "assai", "instagram_users": ["assai_atacadista"]}
    ])

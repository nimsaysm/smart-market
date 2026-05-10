from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime

class PromotionItem(BaseModel):
    """Represents a single grocery deal found during scraping."""
    market_name: str = Field(..., example="Atacadão")
    product_name: str = Field(..., example="Arroz 5kg")
    price: float = Field(..., example=25.90)
    image_url: Optional[str] = None
    extracted_at: datetime = Field(default_factory=datetime.now)

class ScrapeRequest(BaseModel):
    """Input schema for the scrape trigger endpoint."""
    market_ids: List[str] = Field(..., example=["atacadao", "assai"])
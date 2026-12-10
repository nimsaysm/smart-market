from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime


class MarketTarget(BaseModel):
    """A market and the Instagram accounts that publish its promotions."""
    market_id: str = Field(..., examples=["atacadao"])
    instagram_users: List[str] = Field(..., examples=[["atacadao", "atacadaobrasil"]])


class ScrapeRequest(BaseModel):
    """Input schema for the scrape trigger endpoint."""
    markets: List[MarketTarget] = Field(..., examples=[
        {"market_id": "atacadao", "instagram_users": ["atacadao", "atacadaobrasil"]},
        {"market_id": "assai", "instagram_users": ["assai_atacadista"]}
    ])


class AIExtractionItem(BaseModel):
    """Exact shape the Gemini model is asked to return for one promotion image."""
    product_name: str = Field(..., examples=["Arroz Tio João 5kg"])
    price: float = Field(..., examples=[22.90])
    unit: Optional[str] = Field(default=None, examples=["un"])
    promotion_type: Optional[str] = Field(default=None, examples=["Leve 3 Pague 2"])
    notes: Optional[str] = Field(default=None, examples=["Preço válido com o app"])


class PromotionItem(BaseModel):
    """Represents a single grocery deal found during scraping."""
    market_name: str = Field(..., examples=["Atacadão"])
    product_name: str = Field(..., examples=["Arroz 5kg"])
    price: float = Field(..., examples=[25.90])
    unit: Optional[str] = None
    promotion_type: Optional[str] = None
    notes: Optional[str] = None
    image_url: Optional[str] = None
    source_username: Optional[str] = None
    source_url: Optional[str] = None
    extracted_at: datetime = Field(default_factory=datetime.now)


class HealthResponse(BaseModel):
    """Response body for the health check endpoint."""
    status: str = Field(..., examples=["healthy"])
    timestamp: datetime = Field(default_factory=datetime.now)


class ErrorResponse(BaseModel):
    """Standard error body returned by every failing endpoint."""
    error: str = Field(..., examples=["Instagram Session Expired. Please re-authenticate."])
    detail: Optional[str] = None

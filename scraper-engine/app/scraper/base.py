from abc import ABC, abstractmethod
from typing import List
from app.models import PromotionItem

class BaseScraper(ABC):
    """Abstract base class to define the contract for all market scrapers."""
    
    @abstractmethod
    async def run(self) -> List[PromotionItem]:
        """
        Main execution method for the scraper.
        Must be implemented by subclasses (e.g., InstagramScraper, WebScraper).
        """
        pass
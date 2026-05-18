from typing import Optional
from repositories import InMemoryUrlRepository, InMemoryClickRepository
from strategies import RandomAlphanumericStrategy
from services import ShortenerService
from observers import AnalyticsObserver, LoggingObserver

class UrlShortenerApp:
    """
    Facade class that hides the complexity of initializing repositories, 
    strategies, observers, and services.
    """
    def __init__(self):
        # 1. Initialize Repositories
        self.url_repo = InMemoryUrlRepository()
        self.click_repo = InMemoryClickRepository()
        
        # 2. Choose Strategy
        self.strategy = RandomAlphanumericStrategy(length=6)
        
        # 3. Initialize Service
        self.service = ShortenerService(self.url_repo, self.strategy)
        
        # 4. Attach Observers
        self.service.attach(AnalyticsObserver(self.click_repo))
        self.service.attach(LoggingObserver())

    def shorten_url(self, long_url: str, alias: Optional[str] = None) -> str:
        return self.service.shorten(long_url, alias)

    def get_long_url(self, short_code: str) -> str:
        return self.service.expand(short_code)

    def get_stats(self, short_code: str):
        clicks = self.click_repo.get_clicks_by_code(short_code)
        return {
            "short_code": short_code,
            "click_count": len(clicks),
            "last_click": clicks[-1].timestamp if clicks else None
        }
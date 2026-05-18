from typing import Optional
from models import URL, ClickEvent
from repositories import UrlRepository
from strategies import ShortCodeStrategy
from observers import Subject

class ShortenerService(Subject):
    def __init__(self, repository: UrlRepository, strategy: ShortCodeStrategy):
        super().__init__()
        self.repository = repository
        self.strategy = strategy

    def shorten(self, long_url: str, custom_alias: Optional[str] = None) -> str:
        if custom_alias:
            if self.repository.find_by_code(custom_alias):
                raise ValueError(f"Alias '{custom_alias}' is already taken.")
            short_code = custom_alias
        else:
            short_code = self.strategy.generate(long_url)
            # Handle collisions (simple retry)
            while self.repository.find_by_code(short_code):
                short_code = self.strategy.generate(long_url)

        url_obj = URL(long_url=long_url, short_code=short_code, custom_alias=custom_alias)
        self.repository.save(url_obj)
        return short_code

    def expand(self, short_code: str, referrer: Optional[str] = None) -> str:
        url_obj = self.repository.find_by_code(short_code)
        if not url_obj:
            raise ValueError("Short code not found.")
        
        # Notify observers of the click
        event = ClickEvent(short_code=short_code, referrer=referrer)
        self.notify(event)
        
        return url_obj.long_url

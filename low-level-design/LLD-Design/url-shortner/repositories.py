from abc import ABC, abstractmethod
from typing import Dict, List, Optional
from models import URL, ClickEvent

class UrlRepository(ABC):
    @abstractmethod
    def save(self, url: URL) -> None:
        pass

    @abstractmethod
    def find_by_code(self, short_code: str) -> Optional[URL]:
        pass

class ClickRepository(ABC):
    @abstractmethod
    def record_click(self, event: ClickEvent) -> None:
        pass

    @abstractmethod
    def get_clicks_by_code(self, short_code: str) -> List[ClickEvent]:
        pass

class InMemoryUrlRepository(UrlRepository):
    def __init__(self):
        self._urls: Dict[str, URL] = {}

    def save(self, url: URL) -> None:
        self._urls[url.short_code] = url

    def find_by_code(self, short_code: str) -> Optional[URL]:
        return self._urls.get(short_code)

class InMemoryClickRepository(ClickRepository):
    def __init__(self):
        self._clicks: Dict[str, List[ClickEvent]] = {}

    def record_click(self, event: ClickEvent) -> None:
        if event.short_code not in self._clicks:
            self._clicks[event.short_code] = []
        self._clicks[event.short_code].append(event)

    def get_clicks_by_code(self, short_code: str) -> List[ClickEvent]:
        return self._clicks.get(short_code, [])

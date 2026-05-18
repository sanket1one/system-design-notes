from abc import ABC, abstractmethod
from typing import List
from models import ClickEvent
from repositories import ClickRepository

class Observer(ABC):
    @abstractmethod
    def update(self, event: ClickEvent) -> None:
        pass

class Subject:
    def __init__(self):
        self._observers: List[Observer] = []

    def attach(self, observer: Observer) -> None:
        self._observers.append(observer)

    def notify(self, event: ClickEvent) -> None:
        for observer in self._observers:
            observer.update(event)

class AnalyticsObserver(Observer):
    def __init__(self, repository: ClickRepository):
        self.repository = repository

    def update(self, event: ClickEvent) -> None:
        print(f"[Analytics] Recording click for {event.short_code}")
        self.repository.record_click(event)

class LoggingObserver(Observer):
    def update(self, event: ClickEvent) -> None:
        print(f"[Log] URL {event.short_code} was accessed at {event.timestamp}")

from abc import ABC, abstractmethod

class OrderCommand(ABC):
    @abstractmethod
    def execute(self) -> None:
        pass

class ExecutionStrategy(ABC):
    @abstractmethod
    def canExecute(self, order: 'Order', price: float) -> bool:
        pass

class OrderState(ABC):
    @abstractmethod
    def handle(self, order: 'Order') -> None:
        pass

    @abstractmethod
    def cancel(self, order: 'Order') -> None:
        pass

class StockObserver(ABC):
    @abstractmethod
    def update(self, stock: 'Stock') -> None:
        pass

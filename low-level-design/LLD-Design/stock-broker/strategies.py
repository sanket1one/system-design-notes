from base_classes import ExecutionStrategy
from constants import TransactionType

class LimitOrderStrategy(ExecutionStrategy):
    def __init__(self, transaction_type: TransactionType):
        self.type = transaction_type

    def canExecute(self, order: 'Order', price: float) -> bool:
        if self.type == TransactionType.BUY:
            return price <= order.price
        elif self.type == TransactionType.SELL:
            return price >= order.price
        return False

class MarketOrderStrategy(ExecutionStrategy):
    def canExecute(self, order: 'Order', price: float) -> bool:
        # Market orders execute at whatever the current price is
        return True

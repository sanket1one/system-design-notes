from enum import Enum, auto

class OrderStatus(Enum):
    FAILED = auto()
    FILLED = auto()
    PARTIALLY_FILLED = auto()
    CANCELLED = auto()
    OPEN = auto()

class OrderType(Enum):
    LIMIT = auto()
    MARKET = auto()

class TransactionType(Enum):
    BUY = auto()
    SELL = auto()

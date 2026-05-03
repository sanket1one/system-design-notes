from typing import Dict, List
from constants import OrderStatus, OrderType, TransactionType
from base_classes import ExecutionStrategy, OrderState, StockObserver

class Stock:
    def __init__(self, symbol: str, price: float):
        self.symbol = symbol
        self.price = price
        self.observers: List[StockObserver] = []
        
    def addObserver(self, observer: StockObserver) -> None:
        if observer not in self.observers:
            self.observers.append(observer)
            
    def removeObserver(self, observer: StockObserver) -> None:
        if observer in self.observers:
            self.observers.remove(observer)
            
    def notifyObservers(self) -> None:
        for observer in self.observers:
            observer.update(self)

class Account:
    def __init__(self, balance: float):
        self.balance = balance
        self.portfolio: Dict[str, int] = {}
        
    def debit(self, amount: float) -> None:
        if self.balance < amount:
            raise ValueError("Insufficient funds")
        self.balance -= amount
        
    def credit(self, amount: float) -> None:
        self.balance += amount
        
    def addStock(self, symbol: str, quantity: int) -> None:
        self.portfolio[symbol] = self.portfolio.get(symbol, 0) + quantity
        
    def removeStock(self, symbol: str, quantity: int) -> None:
        if self.portfolio.get(symbol, 0) < quantity:
            raise ValueError(f"Insufficient stock quantity for {symbol}")
        self.portfolio[symbol] -= quantity
        if self.portfolio[symbol] == 0:
            del self.portfolio[symbol]
            
    def getStockQuantity(self, symbol: str) -> int:
        return self.portfolio.get(symbol, 0)

class User(StockObserver):
    def __init__(self, userId: str, name: str, account: Account):
        self.userId = userId
        self.name = name
        self.account = account
        
    def orderStatusUpdate(self, order: 'Order') -> None:
        print(f"User {self.name}: Order {order.orderId} status updated to {order.status.name}")
        
    def update(self, stock: Stock) -> None:
        print(f"User {self.name}: Stock {stock.symbol} price updated to {stock.price}")

class Order:
    def __init__(self, orderId: str, price: float, quantity: int, orderType: OrderType, 
                 executionStrategy: ExecutionStrategy, currentState: OrderState, user: User, stock: Stock):
        self.orderId = orderId
        self.price = price
        self.quantity = quantity
        self.type = orderType
        self.executionStrategy = executionStrategy
        self.currentState = currentState
        self.status = OrderStatus.OPEN
        self.user = user
        self.stock = stock
        self.owner = user
        
    def cancel(self) -> None:
        self.currentState.cancel(self)
        
    def notifyOwner(self) -> None:
        self.owner.orderStatusUpdate(self)

class OrderBuilder:
    def __init__(self):
        self._orderId = None
        self._price = None
        self._quantity = None
        self._orderType = None
        self._executionStrategy = None
        self._currentState = None
        self._user = None
        self._stock = None

    def set_orderId(self, orderId: str) -> 'OrderBuilder':
        self._orderId = orderId
        return self

    def set_price(self, price: float) -> 'OrderBuilder':
        self._price = price
        return self

    def set_quantity(self, quantity: int) -> 'OrderBuilder':
        self._quantity = quantity
        return self

    def set_orderType(self, orderType: OrderType) -> 'OrderBuilder':
        self._orderType = orderType
        return self

    def set_executionStrategy(self, executionStrategy: ExecutionStrategy) -> 'OrderBuilder':
        self._executionStrategy = executionStrategy
        return self

    def set_currentState(self, currentState: OrderState) -> 'OrderBuilder':
        self._currentState = currentState
        return self

    def set_user(self, user: User) -> 'OrderBuilder':
        self._user = user
        return self

    def set_stock(self, stock: Stock) -> 'OrderBuilder':
        self._stock = stock
        return self

    def build(self) -> 'Order':
        return Order(
            orderId=self._orderId,
            price=self._price,
            quantity=self._quantity,
            orderType=self._orderType,
            executionStrategy=self._executionStrategy,
            currentState=self._currentState,
            user=self._user,
            stock=self._stock
        )

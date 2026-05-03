from typing import Dict
from models import User, Stock, Account, Order
from exchange import StockExchange
from commands import BuyStockCommand, SellStockCommand

class StockBrokerageSystem:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(StockBrokerageSystem, cls).__new__(cls)
            cls._instance.users = {}
            cls._instance.stocks = {}
        return cls._instance

    @staticmethod
    def getInstance() -> 'StockBrokerageSystem':
        if StockBrokerageSystem._instance is None:
            StockBrokerageSystem()
        return StockBrokerageSystem._instance

    def addStock(self, symbol: str, price: float) -> Stock:
        if symbol not in self.stocks:
            stock = Stock(symbol, price)
            self.stocks[symbol] = stock
        return self.stocks[symbol]

    def registerUser(self, userId: str, name: str, initial_balance: float) -> User:
        if userId not in self.users:
            account = Account(initial_balance)
            user = User(userId, name, account)
            self.users[userId] = user
        return self.users[userId]

    def placeBuyOrder(self, order: Order) -> None:
        exchange = StockExchange.getInstance()
        command = BuyStockCommand(order, order.user.account, exchange)
        command.execute()

    def placeSellOrder(self, order: Order) -> None:
        exchange = StockExchange.getInstance()
        command = SellStockCommand(order, order.user.account, exchange)
        command.execute()

    def cancelOrder(self, order: Order) -> None:
        # Simplistic cancellation
        order.cancel()
        print(f"StockBrokerageSystem: Cancelled order {order.orderId}")

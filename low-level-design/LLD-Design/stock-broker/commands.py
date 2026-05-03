from base_classes import OrderCommand
from models import Order, Account

class BuyStockCommand(OrderCommand):
    def __init__(self, order: Order, account: Account, stockExchange: 'StockExchange'):
        self.order = order
        self.account = account
        self.stockExchange = stockExchange

    def execute(self) -> None:
        total_cost = self.order.price * self.order.quantity
        if self.account.balance >= total_cost:
            # We don't deduct balance here, the trade execution does it, 
            # or maybe we reserve the funds. Let's just place the order in the exchange.
            # Depending on design, we just delegate to stockExchange.placeBuyOrder
            self.stockExchange.placeBuyOrder(self.order)
        else:
            print(f"Insufficient funds to place buy order for {self.order.quantity} of {self.order.stock.symbol}")


class SellStockCommand(OrderCommand):
    def __init__(self, order: Order, account: Account, stockExchange: 'StockExchange'):
        self.order = order
        self.account = account
        self.stockExchange = stockExchange

    def execute(self) -> None:
        stock_quantity = self.account.getStockQuantity(self.order.stock.symbol)
        if stock_quantity >= self.order.quantity:
            # Just place the order in the exchange.
            self.stockExchange.placeSellOrder(self.order)
        else:
            print(f"Insufficient stock quantity to place sell order for {self.order.quantity} of {self.order.stock.symbol}")

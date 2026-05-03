from typing import Dict, List, Optional
from models import Order, Stock
from constants import OrderStatus
from states import FilledState, OpenState, CancelledState

class StockExchange:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(StockExchange, cls).__new__(cls)
            cls._instance.buyOrders = {}
            cls._instance.sellOrders = {}
        return cls._instance

    @staticmethod
    def getInstance() -> 'StockExchange':
        if StockExchange._instance is None:
            StockExchange()
        return StockExchange._instance

    def placeBuyOrder(self, order: Order) -> None:
        symbol = order.stock.symbol
        if symbol not in self.buyOrders:
            self.buyOrders[symbol] = []
        self.buyOrders[symbol].append(order)
        print(f"StockExchange: Placed buy order {order.orderId} for {order.quantity} of {symbol} at {order.price}")
        self.matchOrders(order.stock)

    def placeSellOrder(self, order: Order) -> None:
        symbol = order.stock.symbol
        if symbol not in self.sellOrders:
            self.sellOrders[symbol] = []
        self.sellOrders[symbol].append(order)
        print(f"StockExchange: Placed sell order {order.orderId} for {order.quantity} of {symbol} at {order.price}")
        self.matchOrders(order.stock)

    def findBestBuy(self, orders: List[Order]) -> Optional[Order]:
        best_order = None
        for order in orders:
            if order.status == OrderStatus.OPEN:
                if best_order is None or order.price > best_order.price:
                    best_order = order
        return best_order

    def findBestSell(self, orders: List[Order]) -> Optional[Order]:
        best_order = None
        for order in orders:
            if order.status == OrderStatus.OPEN:
                if best_order is None or order.price < best_order.price:
                    best_order = order
        return best_order

    def matchOrders(self, stock: Stock) -> None:
        symbol = stock.symbol
        buy_orders = self.buyOrders.get(symbol, [])
        sell_orders = self.sellOrders.get(symbol, [])

        while True:
            best_buy = self.findBestBuy(buy_orders)
            best_sell = self.findBestSell(sell_orders)

            if not best_buy or not best_sell:
                break

            # Both orders must be satisfied with the price
            if best_buy.executionStrategy.canExecute(best_buy, best_sell.price) and \
               best_sell.executionStrategy.canExecute(best_sell, best_buy.price):
                
                # The matched price is usually the best_sell price or some average
                matched_price = best_sell.price
                self.executeTrade(best_buy, best_sell, matched_price)
            else:
                break

    def executeTrade(self, buyOrder: Order, sellOrder: Order, price: float) -> None:
        quantity = min(buyOrder.quantity, sellOrder.quantity)
        total_cost = quantity * price

        print(f"Executing Trade: {quantity} of {buyOrder.stock.symbol} at {price}")

        # Update accounts
        buyer_account = buyOrder.user.account
        seller_account = sellOrder.user.account

        buyer_account.debit(total_cost)
        buyer_account.addStock(buyOrder.stock.symbol, quantity)

        seller_account.removeStock(sellOrder.stock.symbol, quantity)
        seller_account.credit(total_cost)

        # Update Order Quantities and Status
        self.updateOrderStatus(buyOrder, quantity)
        self.updateOrderStatus(sellOrder, quantity)

        # Update stock price
        buyOrder.stock.price = price
        buyOrder.stock.notifyObservers()

    def updateOrderStatus(self, order: Order, quantity_traded: int) -> None:
        order.quantity -= quantity_traded
        if order.quantity == 0:
            order.currentState = FilledState()
            order.currentState.handle(order)
        else:
            order.status = OrderStatus.PARTIALLY_FILLED
            order.notifyOwner()

import uuid
from constants import OrderType, TransactionType
from models import Order, OrderBuilder
from states import OpenState
from strategies import LimitOrderStrategy, MarketOrderStrategy
from system import StockBrokerageSystem

class StockBrokerageSystemDemo:
    @staticmethod
    def main():
        # 1. Initialize the system
        brokerage = StockBrokerageSystem.getInstance()

        # 2. Add some stocks
        aapl = brokerage.addStock("AAPL", 150.0)
        msft = brokerage.addStock("MSFT", 300.0)

        # 3. Register users
        user1 = brokerage.registerUser("U1", "Alice", 10000.0)
        user2 = brokerage.registerUser("U2", "Bob", 5000.0)

        # Users observe stocks
        aapl.addObserver(user1)
        aapl.addObserver(user2)
        msft.addObserver(user2)

        # Alice places a LIMIT buy order for 10 AAPL at $145.0
        # Wait, if AAPL is at 150, she's trying to buy lower.
        alice_buy_order = (
            OrderBuilder()
            .set_orderId(str(uuid.uuid4()))
            .set_price(145.0)
            .set_quantity(10)
            .set_orderType(OrderType.LIMIT)
            .set_executionStrategy(LimitOrderStrategy(TransactionType.BUY))
            .set_currentState(OpenState())
            .set_user(user1)
            .set_stock(aapl)
            .build()
        )
        # Handle state initialization
        alice_buy_order.currentState.handle(alice_buy_order)
        brokerage.placeBuyOrder(alice_buy_order)

        # Bob holds some AAPL and wants to sell them at $140.0
        # First give Bob some AAPL stock
        user2.account.addStock("AAPL", 20)

        bob_sell_order = (
            OrderBuilder()
            .set_orderId(str(uuid.uuid4()))
            .set_price(140.0)
            .set_quantity(5)
            .set_orderType(OrderType.LIMIT)
            .set_executionStrategy(LimitOrderStrategy(TransactionType.SELL))
            .set_currentState(OpenState())
            .set_user(user2)
            .set_stock(aapl)
            .build()
        )
        # Handle state initialization
        bob_sell_order.currentState.handle(bob_sell_order)
        brokerage.placeSellOrder(bob_sell_order)

        # Print balances and portfolio
        print(f"\n--- After Trading ---")
        print(f"Alice's Balance: {user1.account.balance}, Portfolio: {user1.account.portfolio}")
        print(f"Bob's Balance: {user2.account.balance}, Portfolio: {user2.account.portfolio}")

if __name__ == "__main__":
    StockBrokerageSystemDemo.main()

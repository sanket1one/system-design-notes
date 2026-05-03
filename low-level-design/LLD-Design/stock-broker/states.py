from base_classes import OrderState
from constants import OrderStatus

class OpenState(OrderState):
    def handle(self, order: 'Order') -> None:
        order.status = OrderStatus.OPEN
        order.notifyOwner()

    def cancel(self, order: 'Order') -> None:
        order.currentState = CancelledState()
        order.currentState.handle(order)


class FilledState(OrderState):
    def handle(self, order: 'Order') -> None:
        order.status = OrderStatus.FILLED
        order.notifyOwner()

    def cancel(self, order: 'Order') -> None:
        raise ValueError("Cannot cancel a filled order")


class CancelledState(OrderState):
    def handle(self, order: 'Order') -> None:
        order.status = OrderStatus.CANCELLED
        order.notifyOwner()

    def cancel(self, order: 'Order') -> None:
        raise ValueError("Order is already cancelled")

from abc import ABC, abstractmethod
from models import Message, User

class ChatObserver(ABC):
    @abstractmethod
    def receive_message(self, message: Message, room_name: str) -> None:
        pass

class UserClient(ChatObserver):
    """
    Acts as the Observer (User interface) that receives notifications.
    """
    def __init__(self, user: User):
        self.user = user

    def receive_message(self, message: Message, room_name: str) -> None:
        if message.sender_id != self.user.user_id:
            print(f"\n[Notification for {self.user.name}]")
            print(f"Room: {room_name}")
            print(f"From: {message.sender_id}")
            print(f"Content: {message.content}")
            print("-" * 20)

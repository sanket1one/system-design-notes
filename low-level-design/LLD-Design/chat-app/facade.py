from typing import Dict
from models import User, MessageType
from factory import MessageFactory
from mediator import ChatServer
from observers import UserClient

class ChatApp:
    """
    Facade to simplify Chat System interactions.
    """
    def __init__(self):
        self.server = ChatServer()
        self.users: Dict[str, UserClient] = {}

    def register_user(self, user_id: str, name: str) -> UserClient:
        user = User(user_id=user_id, name=name)
        client = UserClient(user)
        self.users[user_id] = client
        return client

    def create_group_chat(self, room_id: str, name: str):
        self.server.create_room(room_id, name)

    def join_room(self, user_id: str, room_id: str):
        if user_id in self.users:
            self.server.add_user_to_room(room_id, self.users[user_id])

    def send_text_message(self, sender_id: str, room_id: str, content: str):
        message = MessageFactory.create_message(sender_id, content, MessageType.TEXT)
        self.server.send_message(message, room_id)

    def send_image_message(self, sender_id: str, room_id: str, content: str, url: str):
        message = MessageFactory.create_message(sender_id, content, MessageType.IMAGE, image_url=url)
        self.server.send_message(message, room_id)

from abc import ABC, abstractmethod
from typing import Dict, List
from models import Message, ChatRoom
from observers import ChatObserver

class ChatMediator(ABC):
    @abstractmethod
    def add_user_to_room(self, room_id: str, observer: ChatObserver) -> None:
        pass

    @abstractmethod
    def send_message(self, message: Message, room_id: str) -> None:
        pass

class ChatServer(ChatMediator):
    """
    The Concrete Mediator (and a Singleton in a real app).
    It manages the communication between users and rooms.
    """
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(ChatServer, cls).__new__(cls)
            cls._instance.rooms: Dict[str, ChatRoom] = {}
            cls._instance.user_observers: Dict[str, List[ChatObserver]] = {}
        return cls._instance

    def create_room(self, room_id: str, name: str):
        if room_id not in self.rooms:
            self.rooms[room_id] = ChatRoom(room_id=room_id, name=name)
            self.user_observers[room_id] = []
            print(f"[Server] Room '{name}' created.")

    def add_user_to_room(self, room_id: str, observer: ChatObserver) -> None:
        if room_id in self.user_observers:
            self.user_observers[room_id].append(observer)
            room_name = self.rooms[room_id].name
            print(f"[Server] User joined room: {room_name}")

    def send_message(self, message: Message, room_id: str) -> None:
        if room_id in self.user_observers:
            room_name = self.rooms[room_id].name
            # Notify all observers in the room
            for observer in self.user_observers[room_id]:
                observer.receive_message(message, room_name)

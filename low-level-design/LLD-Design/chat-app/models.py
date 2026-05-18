from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum
from typing import List, Optional

class MessageType(Enum):
    TEXT = "text"
    IMAGE = "image"
    FILE = "file"

@dataclass
class User:
    user_id: str
    name: str
    is_online: bool = False

@dataclass
class Message:
    message_id: str
    sender_id: str
    content: str
    timestamp: datetime = field(default_factory=datetime.now)
    msg_type: MessageType = MessageType.TEXT

@dataclass
class TextMessage(Message):
    msg_type: MessageType = MessageType.TEXT

@dataclass
class ImageMessage(Message):
    image_url: str = ""
    msg_type: MessageType = MessageType.IMAGE

@dataclass
class ChatRoom:
    room_id: str
    name: str
    participants: List[str] = field(default_factory=list)

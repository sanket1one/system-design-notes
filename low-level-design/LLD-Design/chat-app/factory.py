import uuid
from models import MessageType, TextMessage, ImageMessage, Message

class MessageFactory:
    @staticmethod
    def create_message(sender_id: str, content: str, msg_type: MessageType, **kwargs) -> Message:
        message_id = str(uuid.uuid4())
        if msg_type == MessageType.TEXT:
            return TextMessage(message_id=message_id, sender_id=sender_id, content=content)
        elif msg_type == MessageType.IMAGE:
            image_url = kwargs.get("image_url", "")
            return ImageMessage(message_id=message_id, sender_id=sender_id, content=content, image_url=image_url)
        else:
            raise ValueError(f"Unknown message type: {msg_type}")

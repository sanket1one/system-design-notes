from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

@dataclass
class URL:
    long_url: str
    short_code: str
    created_at: datetime = field(default_factory=datetime.now)
    expires_at: Optional[datetime] = None
    custom_alias: Optional[str] = None

@dataclass
class ClickEvent:
    short_code: str
    timestamp: datetime = field(default_factory=datetime.now)
    referrer: Optional[str] = None
    ip_address: Optional[str] = None

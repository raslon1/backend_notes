from datetime import datetime, UTC
from typing import Optional
from dataclasses import dataclass


@dataclass
class Note:
    id: Optional[int]
    title: str
    content: str
    user_id: int
    created_at: Optional[datetime]
    updated_at: Optional[datetime]
    
    def __init__(
        self,
        title: str,
        content: str,
        user_id: int,
        id: Optional[int] = None,
        created_at: Optional[datetime] = None,
        updated_at: Optional[datetime] = None
    ):
        self.id = id
        self.title = title
        self.content = content
        self.user_id = user_id
        self.created_at = created_at or datetime.now(UTC)
        self.updated_at = updated_at or datetime.now(UTC)
    
    def update_content(self, title: str, content: str):
        self.title = title
        self.content = content
        self.updated_at = datetime.now(UTC)
from datetime import datetime, UTC
from typing import Optional
from dataclasses import dataclass


@dataclass
class User:
    id: Optional[int]
    email: str
    hashed_password: str
    is_active: bool
    created_at: Optional[datetime]
    
    def __init__(
        self, 
        email: str, 
        hashed_password: str, 
        is_active: bool = True,
        id: Optional[int] = None,
        created_at: Optional[datetime] = None
    ):
        self.id = id
        self.email = email
        self.hashed_password = hashed_password
        self.is_active = is_active
        self.created_at = created_at or datetime.now(UTC)
    
    def is_authenticated(self) -> bool:
        return self.is_active
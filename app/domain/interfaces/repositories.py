from abc import ABC, abstractmethod
from typing import List, Optional
from app.domain.entities.user import User
from app.domain.entities.note import Note


class IUserRepository(ABC):
    @abstractmethod
    async def create(self, user: User) -> User:
        pass
    
    @abstractmethod
    async def get_by_id(self, user_id: int) -> Optional[User]:
        pass
    
    @abstractmethod
    async def get_by_email(self, email: str) -> Optional[User]:
        pass
    
    @abstractmethod
    async def update(self, user: User) -> User:
        pass
    
    @abstractmethod
    async def delete(self, user_id: int) -> bool:
        pass


class INoteRepository(ABC):
    @abstractmethod
    async def create(self, note: Note) -> Note:
        pass
    
    @abstractmethod
    async def get_by_id(self, note_id: int) -> Optional[Note]:
        pass
    
    @abstractmethod
    async def get_by_user_id(self, user_id: int) -> List[Note]:
        pass
    
    @abstractmethod
    async def update(self, note: Note) -> Note:
        pass
    
    @abstractmethod
    async def delete(self, note_id: int) -> bool:
        pass


class IUnitOfWork(ABC):
    users: IUserRepository
    notes: INoteRepository
    
    @abstractmethod
    async def __aenter__(self):
        pass
    
    @abstractmethod
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        pass
    
    @abstractmethod
    async def commit(self):
        pass
    
    @abstractmethod
    async def rollback(self):
        pass
from typing import List, Optional
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload

from app.domain.entities.user import User
from app.domain.entities.note import Note
from app.domain.interfaces.repositories import IUserRepository, INoteRepository
from app.infrastructure.database.models import UserModel, NoteModel


class SQLAlchemyUserRepository(IUserRepository):
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, user: User) -> User:
        db_user = UserModel(
            email=user.email,
            hashed_password=user.hashed_password,
            is_active=user.is_active,
            created_at=user.created_at
        )
        self.session.add(db_user)
        await self.session.flush()
        await self.session.refresh(db_user)
        
        return User(
            id=db_user.id,
            email=db_user.email,
            hashed_password=db_user.hashed_password,
            is_active=db_user.is_active,
            created_at=db_user.created_at
        )
    
    async def get_by_id(self, user_id: int) -> Optional[User]:
        result = await self.session.execute(
            select(UserModel).where(UserModel.id == user_id)
        )
        db_user = result.scalar_one_or_none()
        
        if db_user:
            return User(
                id=db_user.id,
                email=db_user.email,
                hashed_password=db_user.hashed_password,
                is_active=db_user.is_active,
                created_at=db_user.created_at
            )
        return None
    
    async def get_by_email(self, email: str) -> Optional[User]:
        result = await self.session.execute(
            select(UserModel).where(UserModel.email == email)
        )
        db_user = result.scalar_one_or_none()
        
        if db_user:
            return User(
                id=db_user.id,
                email=db_user.email,
                hashed_password=db_user.hashed_password,
                is_active=db_user.is_active,
                created_at=db_user.created_at
            )
        return None
    
    async def update(self, user: User) -> User:
        result = await self.session.execute(
            select(UserModel).where(UserModel.id == user.id)
        )
        db_user = result.scalar_one_or_none()
        
        if db_user:
            db_user.email = user.email
            db_user.hashed_password = user.hashed_password
            db_user.is_active = user.is_active
            await self.session.flush()
            await self.session.refresh(db_user)
            
            return User(
                id=db_user.id,
                email=db_user.email,
                hashed_password=db_user.hashed_password,
                is_active=db_user.is_active,
                created_at=db_user.created_at
            )
        return user
    
    async def delete(self, user_id: int) -> bool:
        result = await self.session.execute(
            select(UserModel).where(UserModel.id == user_id)
        )
        db_user = result.scalar_one_or_none()
        
        if db_user:
            await self.session.delete(db_user)
            return True
        return False


class SQLAlchemyNoteRepository(INoteRepository):
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create(self, note: Note) -> Note:
        db_note = NoteModel(
            title=note.title,
            content=note.content,
            user_id=note.user_id,
            created_at=note.created_at,
            updated_at=note.updated_at
        )
        self.session.add(db_note)
        await self.session.flush()
        await self.session.refresh(db_note)
        
        return Note(
            id=db_note.id,
            title=db_note.title,
            content=db_note.content,
            user_id=db_note.user_id,
            created_at=db_note.created_at,
            updated_at=db_note.updated_at
        )
    
    async def get_by_id(self, note_id: int) -> Optional[Note]:
        result = await self.session.execute(
            select(NoteModel).where(NoteModel.id == note_id)
        )
        db_note = result.scalar_one_or_none()
        
        if db_note:
            return Note(
                id=db_note.id,
                title=db_note.title,
                content=db_note.content,
                user_id=db_note.user_id,
                created_at=db_note.created_at,
                updated_at=db_note.updated_at
            )
        return None
    
    async def get_by_user_id(self, user_id: int) -> List[Note]:
        result = await self.session.execute(
            select(NoteModel).where(NoteModel.user_id == user_id)
        )
        db_notes = result.scalars().all()
        
        return [
            Note(
                id=db_note.id,
                title=db_note.title,
                content=db_note.content,
                user_id=db_note.user_id,
                created_at=db_note.created_at,
                updated_at=db_note.updated_at
            )
            for db_note in db_notes
        ]
    
    async def update(self, note: Note) -> Note:
        result = await self.session.execute(
            select(NoteModel).where(NoteModel.id == note.id)
        )
        db_note = result.scalar_one_or_none()
        
        if db_note:
            db_note.title = note.title
            db_note.content = note.content
            db_note.updated_at = note.updated_at
            await self.session.flush()
            await self.session.refresh(db_note)
            
            return Note(
                id=db_note.id,
                title=db_note.title,
                content=db_note.content,
                user_id=db_note.user_id,
                created_at=db_note.created_at,
                updated_at=db_note.updated_at
            )
        return note
    
    async def delete(self, note_id: int) -> bool:
        result = await self.session.execute(
            select(NoteModel).where(NoteModel.id == note_id)
        )
        db_note = result.scalar_one_or_none()
        
        if db_note:
            await self.session.delete(db_note)
            return True
        return False
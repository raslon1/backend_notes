from typing import List
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.note import Note
from app.domain.exceptions.exceptions import (
    NoteNotFoundException,
    UnauthorizedAccessException
)
from app.infrastructure.repositories.unit_of_work import SQLAlchemyUnitOfWork
from app.application.dtos.note_dtos import (
    NoteCreateRequest,
    NoteUpdateRequest,
    NoteResponse,
    NoteListResponse
)


class NoteService:
    def __init__(self, session: AsyncSession):
        self.session = session
    
    async def create_note(self, request: NoteCreateRequest, user_id: int) -> NoteResponse:
        async with SQLAlchemyUnitOfWork(self.session) as uow:
            note = Note(
                title=request.title,
                content=request.content,
                user_id=user_id
            )
            
            created_note = await uow.notes.create(note)
            await uow.commit()
            
            return NoteResponse(
                id=created_note.id,
                title=created_note.title,
                content=created_note.content,
                user_id=created_note.user_id,
                created_at=created_note.created_at,
                updated_at=created_note.updated_at
            )
    
    async def get_note(self, note_id: int, user_id: int) -> NoteResponse:
        async with SQLAlchemyUnitOfWork(self.session) as uow:
            note = await uow.notes.get_by_id(note_id)
            if not note:
                raise NoteNotFoundException(note_id)
            
            if note.user_id != user_id:
                raise UnauthorizedAccessException("You don't have access to this note")
            
            return NoteResponse(
                id=note.id,
                title=note.title,
                content=note.content,
                user_id=note.user_id,
                created_at=note.created_at,
                updated_at=note.updated_at
            )
    
    async def get_user_notes(self, user_id: int) -> NoteListResponse:
        async with SQLAlchemyUnitOfWork(self.session) as uow:
            notes = await uow.notes.get_by_user_id(user_id)
            
            note_responses = [
                NoteResponse(
                    id=note.id,
                    title=note.title,
                    content=note.content,
                    user_id=note.user_id,
                    created_at=note.created_at,
                    updated_at=note.updated_at
                )
                for note in notes
            ]
            
            return NoteListResponse(
                notes=note_responses,
                total=len(note_responses)
            )
    
    async def update_note(self, note_id: int, request: NoteUpdateRequest, user_id: int) -> NoteResponse:
        async with SQLAlchemyUnitOfWork(self.session) as uow:
            note = await uow.notes.get_by_id(note_id)
            if not note:
                raise NoteNotFoundException(note_id)
            
            if note.user_id != user_id:
                raise UnauthorizedAccessException("You don't have access to this note")
            
            if request.title is not None:
                note.title = request.title
            if request.content is not None:
                note.content = request.content
            
            note.update_content(note.title, note.content)
            
            updated_note = await uow.notes.update(note)
            await uow.commit()
            
            return NoteResponse(
                id=updated_note.id,
                title=updated_note.title,
                content=updated_note.content,
                user_id=updated_note.user_id,
                created_at=updated_note.created_at,
                updated_at=updated_note.updated_at
            )
    
    async def delete_note(self, note_id: int, user_id: int) -> bool:
        async with SQLAlchemyUnitOfWork(self.session) as uow:
            note = await uow.notes.get_by_id(note_id)
            if not note:
                raise NoteNotFoundException(note_id)
            
            if note.user_id != user_id:
                raise UnauthorizedAccessException("You don't have access to this note")
            
            result = await uow.notes.delete(note_id)
            await uow.commit()
            
            return result
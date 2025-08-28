import pytest
import sys
import unittest.mock
from pathlib import Path
from unittest.mock import AsyncMock
from datetime import datetime, UTC

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from app.application.services.note_service import NoteService
from app.application.dtos.note_dtos import NoteCreateRequest, NoteUpdateRequest
from app.domain.entities.note import Note
from app.domain.exceptions.exceptions import (
    NoteNotFoundException
)


class TestNoteService:
    @pytest.fixture
    def mock_session(self):
        return AsyncMock()

    @pytest.fixture
    def note_service(self, mock_session):
        return NoteService(mock_session)

    @pytest.mark.asyncio
    async def test_create_note_success(self, note_service, mock_session):
        request = NoteCreateRequest(title="Test Note", content="Test content")
        user_id = 1

        created_note = Note(
            id=1,
            title="Test Note",
            content="Test content",
            user_id=user_id,
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC)
        )

        mock_uow = AsyncMock()
        mock_uow.__aenter__.return_value = mock_uow
        mock_uow.notes.create.return_value = created_note

        with unittest.mock.patch(
            'app.application.services.note_service.SQLAlchemyUnitOfWork',
            return_value=mock_uow
        ):
            result = await note_service.create_note(request, user_id)

        assert result.title == "Test Note"
        assert result.content == "Test content"
        assert result.user_id == user_id
        mock_uow.notes.create.assert_called_once()
        mock_uow.commit.assert_called_once()

    @pytest.mark.asyncio
    async def test_get_note_success(self, note_service, mock_session):
        note_id = 1
        user_id = 1

        note = Note(
            id=note_id,
            title="Test Note",
            content="Test content",
            user_id=user_id,
            created_at=datetime.now(UTC),
            updated_at=datetime.now(UTC)
        )

        mock_uow = AsyncMock()
        mock_uow.__aenter__.return_value = mock_uow
        mock_uow.notes.get_by_id.return_value = note

        with unittest.mock.patch(
            'app.application.services.note_service.SQLAlchemyUnitOfWork',
            return_value=mock_uow
        ):
            result = await note_service.get_note(note_id, user_id)

        assert result.id == note_id
        assert result.title == "Test Note"
        assert result.user_id == user_id
        mock_uow.notes.get_by_id.assert_called_once_with(note_id)

    @pytest.mark.asyncio
    async def test_get_note_not_found(self, note_service, mock_session):
        note_id = 999
        user_id = 1

        mock_uow = AsyncMock()
        mock_uow.__aenter__.return_value = mock_uow
        mock_uow.notes.get_by_id.return_value = None

        with unittest.mock.patch(
            'app.application.services.note_service.SQLAlchemyUnitOfWork',
            return_value=mock_uow
        ):
            with pytest.raises(NoteNotFoundException):
                await note_service.get_note(note_id, user_id)


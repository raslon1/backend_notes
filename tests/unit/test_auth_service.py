import pytest
import sys
import unittest.mock
from pathlib import Path
from unittest.mock import AsyncMock
from datetime import datetime, UTC

project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from app.application.services.auth_service import AuthService
from app.application.dtos.auth_dtos import UserRegistrationRequest, UserLoginRequest
from app.domain.entities.user import User
from app.domain.exceptions.exceptions import (
    UserAlreadyExistsException
)


class TestAuthService:
    @pytest.fixture
    def mock_session(self):
        return AsyncMock()

    @pytest.fixture
    def auth_service(self, mock_session):
        return AuthService(mock_session)

    @pytest.mark.asyncio
    async def test_register_user_success(self, auth_service, mock_session):
        request = UserRegistrationRequest(email="test@example.com", password="password123")

        mock_uow = AsyncMock()
        mock_uow.__aenter__.return_value = mock_uow
        mock_uow.users.get_by_email.return_value = None

        created_user = User(
            id=1,
            email="test@example.com",
            hashed_password="hashed_password",
            is_active=True,
            created_at=datetime.now(UTC)
        )
        mock_uow.users.create.return_value = created_user

        with unittest.mock.patch(
            'app.application.services.auth_service.SQLAlchemyUnitOfWork',
            return_value=mock_uow
        ):
            result = await auth_service.register_user(request)

        assert result.email == "test@example.com"
        assert result.is_active is True
        mock_uow.users.get_by_email.assert_called_once_with("test@example.com")
        mock_uow.users.create.assert_called_once()
        mock_uow.commit.assert_called_once()

    @pytest.mark.asyncio
    async def test_register_user_already_exists(self, auth_service, mock_session):
        request = UserRegistrationRequest(email="test@example.com", password="password123")

        existing_user = User(
            id=1,
            email="test@example.com",
            hashed_password="hashed_password",
            is_active=True
        )

        mock_uow = AsyncMock()
        mock_uow.__aenter__.return_value = mock_uow
        mock_uow.users.get_by_email.return_value = existing_user

        with unittest.mock.patch(
            'app.application.services.auth_service.SQLAlchemyUnitOfWork',
            return_value=mock_uow
        ):
            with pytest.raises(UserAlreadyExistsException):
                await auth_service.register_user(request)

    @pytest.mark.asyncio
    async def test_authenticate_user_success(self, auth_service, mock_session):
        request = UserLoginRequest(email="test@example.com", password="password123")

        user = User(
            id=1,
            email="test@example.com",
            hashed_password="$2b$12$hashed_password",
            is_active=True
        )

        mock_uow = AsyncMock()
        mock_uow.__aenter__.return_value = mock_uow
        mock_uow.users.get_by_email.return_value = user

        with unittest.mock.patch(
            'app.application.services.auth_service.SQLAlchemyUnitOfWork',
            return_value=mock_uow
        ), unittest.mock.patch.object(
            auth_service.security_service, 'verify_password', return_value=True
        ), unittest.mock.patch.object(
            auth_service.security_service, 'create_access_token', return_value="access_token"
        ), unittest.mock.patch.object(
            auth_service.security_service, 'create_refresh_token', return_value="refresh_token"
        ):
            result = await auth_service.authenticate_user(request)

        assert result.access_token == "access_token"
        assert result.refresh_token == "refresh_token"
        assert result.token_type == "bearer"
        mock_uow.commit.assert_called_once()


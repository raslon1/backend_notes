from typing import Optional
from datetime import datetime, timedelta, UTC
from sqlalchemy.ext.asyncio import AsyncSession

from app.domain.entities.user import User
from app.domain.exceptions.exceptions import (
    UserAlreadyExistsException, 
    UserNotFoundException,
    InvalidCredentialsException,
    InvalidTokenException
)
from app.infrastructure.security.auth import SecurityService
from app.infrastructure.repositories.unit_of_work import SQLAlchemyUnitOfWork
from app.infrastructure.database.models import RefreshTokenModel
from app.application.dtos.auth_dtos import (
    UserRegistrationRequest, 
    UserLoginRequest, 
    TokenResponse,
    UserResponse
)
from config import settings


class AuthService:
    def __init__(self, session: AsyncSession):
        self.session = session
        self.security_service = SecurityService()
    
    async def register_user(self, request: UserRegistrationRequest) -> UserResponse:
        async with SQLAlchemyUnitOfWork(self.session) as uow:
            existing_user = await uow.users.get_by_email(request.email)
            if existing_user:
                raise UserAlreadyExistsException(request.email)
            
            hashed_password = self.security_service.get_password_hash(request.password)
            user = User(
                email=request.email,
                hashed_password=hashed_password,
                is_active=True
            )
            
            created_user = await uow.users.create(user)
            await uow.commit()
            
            return UserResponse(
                id=created_user.id,
                email=created_user.email,
                is_active=created_user.is_active,
                created_at=created_user.created_at
            )
    
    async def authenticate_user(self, request: UserLoginRequest) -> TokenResponse:
        async with SQLAlchemyUnitOfWork(self.session) as uow:
            user = await uow.users.get_by_email(request.email)
            if not user or not self.security_service.verify_password(request.password, user.hashed_password):
                raise InvalidCredentialsException()
            
            if not user.is_active:
                raise InvalidCredentialsException()
            
            access_token = self.security_service.create_access_token(
                data={"sub": str(user.id)}
            )
            refresh_token = self.security_service.create_refresh_token(
                data={"sub": str(user.id)}
            )
            
            
            refresh_token_model = RefreshTokenModel(
                token=refresh_token,
                user_id=user.id,
                expires_at=datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days)
            )
            self.session.add(refresh_token_model)
            await uow.commit()
            
            return TokenResponse(
                access_token=access_token,
                refresh_token=refresh_token,
                token_type="bearer"
            )
    
    async def refresh_access_token(self, refresh_token: str) -> TokenResponse:
        try:
            payload = self.security_service.verify_token(refresh_token, "refresh")
            user_id = int(payload.get("sub"))
            
            if not await self._is_refresh_token_valid(refresh_token):
                raise InvalidTokenException("Invalid refresh token")
            
            access_token = self.security_service.create_access_token(
                data={"sub": str(user_id)}
            )
            new_refresh_token = self.security_service.create_refresh_token(
                data={"sub": str(user_id)}
            )
            
            # Use a single transaction for both operations
            await self._revoke_refresh_token(refresh_token)
            
            # Store new refresh token
            refresh_token_model = RefreshTokenModel(
                token=new_refresh_token,
                user_id=user_id,
                expires_at=datetime.now(UTC) + timedelta(days=settings.refresh_token_expire_days)
            )
            self.session.add(refresh_token_model)
            await self.session.commit()
            
            return TokenResponse(
                access_token=access_token,
                refresh_token=new_refresh_token,
                token_type="bearer"
            )
        
        except Exception:
            raise InvalidTokenException("Invalid refresh token")
    
    async def logout(self, refresh_token: str) -> bool:
        return await self._revoke_refresh_token(refresh_token)
    
    async def get_current_user(self, access_token: str) -> UserResponse:
        user_id = self.security_service.get_user_id_from_token(access_token)
        
        async with SQLAlchemyUnitOfWork(self.session) as uow:
            user = await uow.users.get_by_id(user_id)
            if not user or not user.is_active:
                raise UserNotFoundException(user_id=user_id)
            
            return UserResponse(
                id=user.id,
                email=user.email,
                is_active=user.is_active,
                created_at=user.created_at
            )
    
    async def _is_refresh_token_valid(self, token: str) -> bool:
        from sqlalchemy.future import select
        result = await self.session.execute(
            select(RefreshTokenModel).where(
                RefreshTokenModel.token == token,
                RefreshTokenModel.is_revoked == False,
                RefreshTokenModel.expires_at > datetime.now(UTC)
            )
        )
        return result.scalar_one_or_none() is not None
    
    async def _revoke_refresh_token(self, token: str) -> bool:
        from sqlalchemy.future import select
        result = await self.session.execute(
            select(RefreshTokenModel).where(RefreshTokenModel.token == token)
        )
        refresh_token = result.scalar_one_or_none()
        
        if refresh_token:
            refresh_token.is_revoked = True
            await self.session.commit()
            return True
        return False
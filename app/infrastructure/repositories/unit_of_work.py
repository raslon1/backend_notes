from sqlalchemy.ext.asyncio import AsyncSession
from app.domain.interfaces.repositories import IUnitOfWork, IUserRepository, INoteRepository
from app.infrastructure.repositories.repositories import SQLAlchemyUserRepository, SQLAlchemyNoteRepository


class SQLAlchemyUnitOfWork(IUnitOfWork):
    def __init__(self, session: AsyncSession):
        self._session = session
        
    async def __aenter__(self):
        self.users: IUserRepository = SQLAlchemyUserRepository(self._session)
        self.notes: INoteRepository = SQLAlchemyNoteRepository(self._session)
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        if exc_type is not None:
            await self.rollback()
        await self._session.close()
    
    async def commit(self):
        await self._session.commit()
    
    async def rollback(self):
        await self._session.rollback()
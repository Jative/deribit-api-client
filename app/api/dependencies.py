"""FastAPI dependencies."""
from typing import AsyncGenerator
from sqlalchemy.ext.asyncio import AsyncSession
from fastapi import Depends

from app.infrastructure.database import get_db_session
from app.repositories.price_repository import PriceRepository
from app.services.price_service import PriceService


async def get_price_repository(
    session: AsyncSession = Depends(get_db_session),
) -> AsyncGenerator[PriceRepository, None]:
    """
    Dependency to get price repository.
    
    Args:
        session: Database session (injected by FastAPI)
    
    Yields:
        PriceRepository instance
    """
    repository = PriceRepository(session)
    yield repository


async def get_price_service(
    session: AsyncSession = Depends(get_db_session),
) -> AsyncGenerator[PriceService, None]:
    """
    Dependency to get price service.
    
    Args:
        session: Database session (injected by FastAPI)
    
    Yields:
        PriceService instance
    """
    repository = PriceRepository(session)
    yield PriceService(repository)
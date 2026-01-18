"""Repository for price data access."""
from typing import List, Optional, Protocol
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession
import logging

from app.domain.models import CryptoPrice
from app.domain.schemas import PriceCreate

logger = logging.getLogger(__name__)


class PriceRepositoryInterface(Protocol):
    """Interface for price repository."""
    
    async def create(self, price_data: PriceCreate) -> CryptoPrice:
        """Create a new price record."""
        ...
    
    async def get_all_by_ticker(self, ticker: str) -> List[CryptoPrice]:
        """Get all prices for a specific ticker."""
        ...
    
    async def get_latest_by_ticker(self, ticker: str) -> Optional[CryptoPrice]:
        """Get the latest price for a specific ticker."""
        ...
    
    async def get_by_ticker_and_date_range(
        self,
        ticker: str,
        start_timestamp: Optional[int] = None,
        end_timestamp: Optional[int] = None,
    ) -> List[CryptoPrice]:
        """Get prices for a ticker within a date range."""
        ...


class PriceRepository:
    """Repository for managing crypto price data."""
    
    def __init__(self, session: AsyncSession):
        """
        Initialize repository.
        
        Args:
            session: Database session
        """
        self._session = session
    
    async def create(self, price_data: PriceCreate) -> CryptoPrice:
        """
        Create a new price record.
        
        Args:
            price_data: Price data to create
        
        Returns:
            Created price record
        """
        price = CryptoPrice(
            ticker=price_data.ticker,
            price=price_data.price,
            timestamp=price_data.timestamp,
        )
        
        self._session.add(price)
        await self._session.commit()
        await self._session.refresh(price)
        
        logger.debug(f"Created price record: {price}")
        return price
    
    async def get_all_by_ticker(self, ticker: str) -> List[CryptoPrice]:
        """
        Get all prices for a specific ticker.
        
        Args:
            ticker: Cryptocurrency ticker
        
        Returns:
            List of price records
        """
        stmt = (
            select(CryptoPrice)
            .where(CryptoPrice.ticker == ticker)
            .order_by(CryptoPrice.timestamp.desc())
        )
        
        result = await self._session.execute(stmt)
        prices = result.scalars().all()
        
        logger.debug(f"Retrieved {len(prices)} prices for ticker: {ticker}")
        return list(prices)
    
    async def get_latest_by_ticker(self, ticker: str) -> Optional[CryptoPrice]:
        """
        Get the latest price for a specific ticker.
        
        Args:
            ticker: Cryptocurrency ticker
        
        Returns:
            Latest price record or None
        """
        stmt = (
            select(CryptoPrice)
            .where(CryptoPrice.ticker == ticker)
            .order_by(CryptoPrice.timestamp.desc())
            .limit(1)
        )
        
        result = await self._session.execute(stmt)
        price = result.scalar_one_or_none()
        
        if price:
            logger.debug(f"Retrieved latest price for ticker: {ticker}")
        else:
            logger.debug(f"No prices found for ticker: {ticker}")
        
        return price
    
    async def get_by_ticker_and_date_range(
        self,
        ticker: str,
        start_timestamp: Optional[int] = None,
        end_timestamp: Optional[int] = None,
    ) -> List[CryptoPrice]:
        """
        Get prices for a ticker within a date range.
        
        Args:
            ticker: Cryptocurrency ticker
            start_timestamp: Start timestamp (inclusive)
            end_timestamp: End timestamp (inclusive)
        
        Returns:
            List of price records
        """
        conditions = [CryptoPrice.ticker == ticker]
        
        if start_timestamp is not None:
            conditions.append(CryptoPrice.timestamp >= start_timestamp)
        
        if end_timestamp is not None:
            conditions.append(CryptoPrice.timestamp <= end_timestamp)
        
        stmt = (
            select(CryptoPrice)
            .where(and_(*conditions))
            .order_by(CryptoPrice.timestamp.desc())
        )
        
        result = await self._session.execute(stmt)
        prices = result.scalars().all()
        
        logger.debug(
            f"Retrieved {len(prices)} prices for ticker: {ticker} "
            f"(start: {start_timestamp}, end: {end_timestamp})"
        )
        return list(prices)
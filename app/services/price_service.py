"""Service layer for price operations."""
from typing import List, Optional
import logging
import time

from app.repositories.price_repository import PriceRepository
from app.domain.schemas import PriceCreate, PriceResponse
from app.domain.models import CryptoPrice

logger = logging.getLogger(__name__)


class PriceServiceError(Exception):
    """Base exception for price service errors."""
    pass


class PriceService:
    """Service for managing cryptocurrency prices."""
    
    def __init__(self, repository: PriceRepository):
        """
        Initialize price service.
        
        Args:
            repository: Price repository instance
        """
        self._repository = repository
    
    async def save_price(
        self,
        ticker: str,
        price: float,
        timestamp: Optional[int] = None,
    ) -> PriceResponse:
        """
        Save a price record.
        
        Args:
            ticker: Cryptocurrency ticker
            price: Price value
            timestamp: Unix timestamp (defaults to current time)
        
        Returns:
            Created price record
        
        Raises:
            PriceServiceError: If save operation fails
        """
        if timestamp is None:
            timestamp = int(time.time())
        
        try:
            price_data = PriceCreate(
                ticker=ticker,
                price=price,
                timestamp=timestamp,
            )
            
            created_price = await self._repository.create(price_data)
            
            logger.info(
                f"Saved price for {ticker}: {price} at timestamp {timestamp}"
            )
            
            return PriceResponse.model_validate(created_price)
        
        except Exception as e:
            error_msg = f"Failed to save price for {ticker}: {e}"
            logger.error(error_msg)
            raise PriceServiceError(error_msg) from e
    
    async def get_all_prices(self, ticker: str) -> List[PriceResponse]:
        """
        Get all prices for a ticker.
        
        Args:
            ticker: Cryptocurrency ticker
        
        Returns:
            List of price records
        
        Raises:
            PriceServiceError: If retrieval fails
        """
        try:
            prices = await self._repository.get_all_by_ticker(ticker)
            
            return [
                PriceResponse.model_validate(price)
                for price in prices
            ]
        
        except Exception as e:
            error_msg = f"Failed to get prices for {ticker}: {e}"
            logger.error(error_msg)
            raise PriceServiceError(error_msg) from e
    
    async def get_latest_price(self, ticker: str) -> Optional[PriceResponse]:
        """
        Get the latest price for a ticker.
        
        Args:
            ticker: Cryptocurrency ticker
        
        Returns:
            Latest price record or None
        
        Raises:
            PriceServiceError: If retrieval fails
        """
        try:
            price = await self._repository.get_latest_by_ticker(ticker)
            
            if price is None:
                return None
            
            return PriceResponse.model_validate(price)
        
        except Exception as e:
            error_msg = f"Failed to get latest price for {ticker}: {e}"
            logger.error(error_msg)
            raise PriceServiceError(error_msg) from e
    
    async def get_prices_by_date_range(
        self,
        ticker: str,
        start_timestamp: Optional[int] = None,
        end_timestamp: Optional[int] = None,
    ) -> List[PriceResponse]:
        """
        Get prices within a date range.
        
        Args:
            ticker: Cryptocurrency ticker
            start_timestamp: Start timestamp (inclusive)
            end_timestamp: End timestamp (inclusive)
        
        Returns:
            List of price records
        
        Raises:
            PriceServiceError: If retrieval fails
        """
        try:
            prices = await self._repository.get_by_ticker_and_date_range(
                ticker=ticker,
                start_timestamp=start_timestamp,
                end_timestamp=end_timestamp,
            )
            
            return [
                PriceResponse.model_validate(price)
                for price in prices
            ]
        
        except Exception as e:
            error_msg = (
                f"Failed to get prices for {ticker} "
                f"(start: {start_timestamp}, end: {end_timestamp}): {e}"
            )
            logger.error(error_msg)
            raise PriceServiceError(error_msg) from e
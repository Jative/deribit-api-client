"""Tests for price service."""
import pytest
from unittest.mock import AsyncMock, MagicMock
from sqlalchemy.ext.asyncio import AsyncSession

from app.services.price_service import PriceService, PriceServiceError
from app.repositories.price_repository import PriceRepository
from app.domain.models import CryptoPrice


@pytest.fixture
def mock_repository():
    """Create mock repository."""
    return AsyncMock(spec=PriceRepository)


@pytest.mark.asyncio
async def test_save_price(mock_repository, sample_price_data):
    """Test saving a price."""
    service = PriceService(mock_repository)
    
    # Mock repository response
    mock_price = CryptoPrice(
        id=1,
        ticker=sample_price_data["ticker"],
        price=sample_price_data["price"],
        timestamp=sample_price_data["timestamp"],
    )
    mock_repository.create.return_value = mock_price
    
    # Save price
    result = await service.save_price(
        ticker=sample_price_data["ticker"],
        price=sample_price_data["price"],
        timestamp=sample_price_data["timestamp"],
    )
    
    assert result.ticker == sample_price_data["ticker"]
    assert result.price == sample_price_data["price"]
    assert result.timestamp == sample_price_data["timestamp"]
    mock_repository.create.assert_called_once()


@pytest.mark.asyncio
async def test_save_price_with_default_timestamp(mock_repository, sample_price_data):
    """Test saving a price with default timestamp."""
    service = PriceService(mock_repository)
    
    mock_price = CryptoPrice(
        id=1,
        ticker=sample_price_data["ticker"],
        price=sample_price_data["price"],
        timestamp=1704067200,
    )
    mock_repository.create.return_value = mock_price
    
    result = await service.save_price(
        ticker=sample_price_data["ticker"],
        price=sample_price_data["price"],
    )
    
    assert result.ticker == sample_price_data["ticker"]
    assert result.price == sample_price_data["price"]
    assert result.timestamp > 0


@pytest.mark.asyncio
async def test_get_all_prices(mock_repository, sample_price_data):
    """Test getting all prices for a ticker."""
    service = PriceService(mock_repository)
    
    mock_prices = [
        CryptoPrice(
            id=i,
            ticker=sample_price_data["ticker"],
            price=sample_price_data["price"] + i * 100,
            timestamp=sample_price_data["timestamp"] + i * 60,
        )
        for i in range(3)
    ]
    mock_repository.get_all_by_ticker.return_value = mock_prices
    
    results = await service.get_all_prices(sample_price_data["ticker"])
    
    assert len(results) == 3
    assert all(r.ticker == sample_price_data["ticker"] for r in results)
    mock_repository.get_all_by_ticker.assert_called_once_with(
        sample_price_data["ticker"]
    )


@pytest.mark.asyncio
async def test_get_latest_price(mock_repository, sample_price_data):
    """Test getting the latest price."""
    service = PriceService(mock_repository)
    
    mock_price = CryptoPrice(
        id=1,
        ticker=sample_price_data["ticker"],
        price=sample_price_data["price"],
        timestamp=sample_price_data["timestamp"],
    )
    mock_repository.get_latest_by_ticker.return_value = mock_price
    
    result = await service.get_latest_price(sample_price_data["ticker"])
    
    assert result is not None
    assert result.ticker == sample_price_data["ticker"]
    mock_repository.get_latest_by_ticker.assert_called_once_with(
        sample_price_data["ticker"]
    )


@pytest.mark.asyncio
async def test_get_latest_price_not_found(mock_repository):
    """Test getting latest price when none exists."""
    service = PriceService(mock_repository)
    
    mock_repository.get_latest_by_ticker.return_value = None
    
    result = await service.get_latest_price("btc_usd")
    
    assert result is None


@pytest.mark.asyncio
async def test_get_prices_by_date_range(mock_repository, sample_price_data):
    """Test getting prices by date range."""
    service = PriceService(mock_repository)
    
    mock_prices = [
        CryptoPrice(
            id=i,
            ticker=sample_price_data["ticker"],
            price=sample_price_data["price"],
            timestamp=sample_price_data["timestamp"] + i * 60,
        )
        for i in range(2)
    ]
    mock_repository.get_by_ticker_and_date_range.return_value = mock_prices
    
    start_ts = 1704067200
    end_ts = 1704067320
    
    results = await service.get_prices_by_date_range(
        ticker=sample_price_data["ticker"],
        start_timestamp=start_ts,
        end_timestamp=end_ts,
    )
    
    assert len(results) == 2
    mock_repository.get_by_ticker_and_date_range.assert_called_once_with(
        ticker=sample_price_data["ticker"],
        start_timestamp=start_ts,
        end_timestamp=end_ts,
    )


@pytest.mark.asyncio
async def test_save_price_error_handling(mock_repository, sample_price_data):
    """Test error handling when saving price."""
    service = PriceService(mock_repository)
    
    mock_repository.create.side_effect = Exception("Database error")
    
    with pytest.raises(PriceServiceError):
        await service.save_price(
            ticker=sample_price_data["ticker"],
            price=sample_price_data["price"],
        )
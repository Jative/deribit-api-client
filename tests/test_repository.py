"""Tests for price repository."""
import pytest
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.price_repository import PriceRepository
from app.domain.schemas import PriceCreate


@pytest.mark.asyncio
async def test_create_price(test_session: AsyncSession, sample_price_data):
    """Test creating a price record."""
    repository = PriceRepository(test_session)
    
    price_data = PriceCreate(**sample_price_data)
    created_price = await repository.create(price_data)
    
    assert created_price.id is not None
    assert created_price.ticker == sample_price_data["ticker"]
    assert created_price.price == sample_price_data["price"]
    assert created_price.timestamp == sample_price_data["timestamp"]


@pytest.mark.asyncio
async def test_get_all_by_ticker(test_session: AsyncSession, sample_price_data):
    """Test retrieving all prices for a ticker."""
    repository = PriceRepository(test_session)
    
    # Create multiple price records
    for i in range(3):
        price_data = PriceCreate(
            ticker=sample_price_data["ticker"],
            price=sample_price_data["price"] + i * 100,
            timestamp=sample_price_data["timestamp"] + i * 60,
        )
        await repository.create(price_data)
    
    # Retrieve all prices
    prices = await repository.get_all_by_ticker(sample_price_data["ticker"])
    
    assert len(prices) == 3
    assert all(p.ticker == sample_price_data["ticker"] for p in prices)


@pytest.mark.asyncio
async def test_get_latest_by_ticker(test_session: AsyncSession, sample_price_data):
    """Test retrieving the latest price for a ticker."""
    repository = PriceRepository(test_session)
    
    # Create multiple price records with different timestamps
    timestamps = [1704067200, 1704067260, 1704067320]
    
    for ts in timestamps:
        price_data = PriceCreate(
            ticker=sample_price_data["ticker"],
            price=sample_price_data["price"],
            timestamp=ts,
        )
        await repository.create(price_data)
    
    # Get latest price
    latest_price = await repository.get_latest_by_ticker(sample_price_data["ticker"])
    
    assert latest_price is not None
    assert latest_price.timestamp == max(timestamps)


@pytest.mark.asyncio
async def test_get_latest_by_ticker_no_data(test_session: AsyncSession):
    """Test getting latest price when no data exists."""
    repository = PriceRepository(test_session)
    
    latest_price = await repository.get_latest_by_ticker("btc_usd")
    
    assert latest_price is None


@pytest.mark.asyncio
async def test_get_by_ticker_and_date_range(
    test_session: AsyncSession,
    sample_price_data,
):
    """Test retrieving prices within a date range."""
    repository = PriceRepository(test_session)
    
    # Create prices with different timestamps
    timestamps = [1704067200, 1704067260, 1704067320, 1704067380]
    
    for ts in timestamps:
        price_data = PriceCreate(
            ticker=sample_price_data["ticker"],
            price=sample_price_data["price"],
            timestamp=ts,
        )
        await repository.create(price_data)
    
    # Get prices in range
    prices = await repository.get_by_ticker_and_date_range(
        ticker=sample_price_data["ticker"],
        start_timestamp=1704067260,
        end_timestamp=1704067320,
    )
    
    assert len(prices) == 2
    assert all(
        1704067260 <= p.timestamp <= 1704067320
        for p in prices
    )


@pytest.mark.asyncio
async def test_get_by_ticker_and_date_range_start_only(
    test_session: AsyncSession,
    sample_price_data,
):
    """Test retrieving prices with only start date."""
    repository = PriceRepository(test_session)
    
    timestamps = [1704067200, 1704067260, 1704067320]
    
    for ts in timestamps:
        price_data = PriceCreate(
            ticker=sample_price_data["ticker"],
            price=sample_price_data["price"],
            timestamp=ts,
        )
        await repository.create(price_data)
    
    prices = await repository.get_by_ticker_and_date_range(
        ticker=sample_price_data["ticker"],
        start_timestamp=1704067260,
    )
    
    assert len(prices) == 2
    assert all(p.timestamp >= 1704067260 for p in prices)
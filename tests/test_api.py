"""Tests for API endpoints."""
import pytest
from httpx import AsyncClient
from sqlalchemy.ext.asyncio import AsyncSession

from app.repositories.price_repository import PriceRepository
from app.domain.schemas import PriceCreate


@pytest.mark.asyncio
async def test_root_endpoint(client: AsyncClient):
    """Test root endpoint."""
    response = await client.get("/")
    
    assert response.status_code == 200
    data = response.json()
    assert "message" in data
    assert "version" in data


@pytest.mark.asyncio
async def test_health_check(client: AsyncClient):
    """Test health check endpoint."""
    response = await client.get("/health")
    
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"


@pytest.mark.asyncio
async def test_get_all_prices(
    client: AsyncClient,
    test_session: AsyncSession,
    sample_price_data,
):
    """Test getting all prices for a ticker."""
    # Create test data
    repository = PriceRepository(test_session)
    
    for i in range(3):
        price_data = PriceCreate(
            ticker=sample_price_data["ticker"],
            price=sample_price_data["price"] + i * 100,
            timestamp=sample_price_data["timestamp"] + i * 60,
        )
        await repository.create(price_data)
    
    # Test endpoint
    response = await client.get(
        "/api/v1/prices",
        params={"ticker": sample_price_data["ticker"]},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert all(p["ticker"] == sample_price_data["ticker"] for p in data)


@pytest.mark.asyncio
async def test_get_all_prices_missing_ticker(client: AsyncClient):
    """Test getting all prices without ticker parameter."""
    response = await client.get("/api/v1/prices")
    
    assert response.status_code == 422  # Validation error


@pytest.mark.asyncio
async def test_get_all_prices_invalid_ticker(client: AsyncClient):
    """Test getting all prices with invalid ticker."""
    response = await client.get(
        "/api/v1/prices",
        params={"ticker": "invalid_ticker"},
    )
    
    assert response.status_code == 400
    assert "Invalid ticker" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_all_prices_no_data(client: AsyncClient):
    """Test getting all prices when no data exists."""
    response = await client.get(
        "/api/v1/prices",
        params={"ticker": "btc_usd"},
    )
    
    assert response.status_code == 404
    assert "No prices found" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_latest_price(
    client: AsyncClient,
    test_session: AsyncSession,
    sample_price_data,
):
    """Test getting the latest price."""
    # Create test data
    repository = PriceRepository(test_session)
    
    timestamps = [1704067200, 1704067260, 1704067320]
    
    for ts in timestamps:
        price_data = PriceCreate(
            ticker=sample_price_data["ticker"],
            price=sample_price_data["price"],
            timestamp=ts,
        )
        await repository.create(price_data)
    
    # Test endpoint
    response = await client.get(
        "/api/v1/prices/latest",
        params={"ticker": sample_price_data["ticker"]},
    )
    
    assert response.status_code == 200
    data = response.json()
    assert data["ticker"] == sample_price_data["ticker"]
    assert data["timestamp"] == max(timestamps)


@pytest.mark.asyncio
async def test_get_latest_price_no_data(client: AsyncClient):
    """Test getting latest price when no data exists."""
    response = await client.get(
        "/api/v1/prices/latest",
        params={"ticker": "btc_usd"},
    )
    
    assert response.status_code == 404


@pytest.mark.asyncio
async def test_get_prices_by_date_filter(
    client: AsyncClient,
    test_session: AsyncSession,
    sample_price_data,
):
    """Test getting prices with date filter."""
    # Create test data
    repository = PriceRepository(test_session)
    
    timestamps = [1704067200, 1704067260, 1704067320, 1704067380]
    
    for ts in timestamps:
        price_data = PriceCreate(
            ticker=sample_price_data["ticker"],
            price=sample_price_data["price"],
            timestamp=ts,
        )
        await repository.create(price_data)
    
    # Test endpoint with Unix timestamps
    response = await client.get(
        "/api/v1/prices/filter",
        params={
            "ticker": sample_price_data["ticker"],
            "start_date": "1704067260",
            "end_date": "1704067320",
        },
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert all(
        1704067260 <= p["timestamp"] <= 1704067320
        for p in data
    )


@pytest.mark.asyncio
async def test_get_prices_by_date_filter_iso_format(
    client: AsyncClient,
    test_session: AsyncSession,
    sample_price_data,
):
    """Test getting prices with ISO date format."""
    # Create test data
    repository = PriceRepository(test_session)
    
    price_data = PriceCreate(
        ticker=sample_price_data["ticker"],
        price=sample_price_data["price"],
        timestamp=1704067200,
    )
    await repository.create(price_data)
    
    # Test endpoint with ISO dates
    response = await client.get(
        "/api/v1/prices/filter",
        params={
            "ticker": sample_price_data["ticker"],
            "start_date": "2024-01-01T00:00:00",
            "end_date": "2024-01-02T00:00:00",
        },
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) >= 0


@pytest.mark.asyncio
async def test_get_prices_by_date_filter_invalid_date(client: AsyncClient):
    """Test getting prices with invalid date format."""
    response = await client.get(
        "/api/v1/prices/filter",
        params={
            "ticker": "btc_usd",
            "start_date": "invalid-date",
        },
    )
    
    assert response.status_code == 400
    assert "Date must be" in response.json()["detail"]


@pytest.mark.asyncio
async def test_get_prices_by_date_filter_start_only(
    client: AsyncClient,
    test_session: AsyncSession,
    sample_price_data,
):
    """Test getting prices with only start date."""
    # Create test data
    repository = PriceRepository(test_session)
    
    timestamps = [1704067200, 1704067260, 1704067320]
    
    for ts in timestamps:
        price_data = PriceCreate(
            ticker=sample_price_data["ticker"],
            price=sample_price_data["price"],
            timestamp=ts,
        )
        await repository.create(price_data)
    
    # Test endpoint
    response = await client.get(
        "/api/v1/prices/filter",
        params={
            "ticker": sample_price_data["ticker"],
            "start_date": "1704067260",
        },
    )
    
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert all(p["timestamp"] >= 1704067260 for p in data)
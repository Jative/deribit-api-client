"""API routes for cryptocurrency prices."""
from fastapi import APIRouter, Depends, HTTPException, Query
from typing import List, Optional
import logging

from app.services.price_service import PriceService, PriceServiceError
from app.domain.schemas import PriceResponse, PriceFilter
from app.api.dependencies import get_price_service

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api/v1", tags=["prices"])


@router.get(
    "/prices",
    response_model=List[PriceResponse],
    summary="Get all prices for a ticker",
    description="Retrieve all saved price records for the specified cryptocurrency ticker.",
)
async def get_all_prices(
    ticker: str = Query(
        ...,
        description="Cryptocurrency ticker (btc_usd or eth_usd)",
        example="btc_usd",
    ),
    service: PriceService = Depends(get_price_service),
) -> List[PriceResponse]:
    """
    Get all saved price records for a specific ticker.
    
    Args:
        ticker: Cryptocurrency ticker
        service: Price service dependency
    
    Returns:
        List of price records
    
    Raises:
        HTTPException: If ticker is invalid or retrieval fails
    """
    if not ticker:
        raise HTTPException(
            status_code=400,
            detail="Ticker parameter is required",
        )
    
    ticker = ticker.lower()
    
    if ticker not in ["btc_usd", "eth_usd"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid ticker. Must be 'btc_usd' or 'eth_usd'",
        )
    
    try:
        prices = await service.get_all_prices(ticker)
        
        if not prices:
            raise HTTPException(
                status_code=404,
                detail=f"No prices found for ticker: {ticker}",
            )
        
        logger.info(f"Retrieved {len(prices)} prices for ticker: {ticker}")
        return prices
    
    except PriceServiceError as e:
        logger.error(f"Service error: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve prices",
        )


@router.get(
    "/prices/latest",
    response_model=PriceResponse,
    summary="Get latest price for a ticker",
    description="Retrieve the most recent price record for the specified cryptocurrency ticker.",
)
async def get_latest_price(
    ticker: str = Query(
        ...,
        description="Cryptocurrency ticker (btc_usd or eth_usd)",
        example="btc_usd",
    ),
    service: PriceService = Depends(get_price_service),
) -> PriceResponse:
    """
    Get the latest price for a specific ticker.
    
    Args:
        ticker: Cryptocurrency ticker
        service: Price service dependency
    
    Returns:
        Latest price record
    
    Raises:
        HTTPException: If ticker is invalid or no data found
    """
    if not ticker:
        raise HTTPException(
            status_code=400,
            detail="Ticker parameter is required",
        )
    
    ticker = ticker.lower()
    
    if ticker not in ["btc_usd", "eth_usd"]:
        raise HTTPException(
            status_code=400,
            detail="Invalid ticker. Must be 'btc_usd' or 'eth_usd'",
        )
    
    try:
        price = await service.get_latest_price(ticker)
        
        if price is None:
            raise HTTPException(
                status_code=404,
                detail=f"No prices found for ticker: {ticker}",
            )
        
        logger.info(f"Retrieved latest price for ticker: {ticker}")
        return price
    
    except PriceServiceError as e:
        logger.error(f"Service error: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve latest price",
        )


@router.get(
    "/prices/filter",
    response_model=List[PriceResponse],
    summary="Get prices with date filter",
    description=(
        "Retrieve price records for the specified ticker within a date range. "
        "Dates can be provided in ISO 8601 format or as Unix timestamps."
    ),
)
async def get_prices_by_date(
    ticker: str = Query(
        ...,
        description="Cryptocurrency ticker (btc_usd or eth_usd)",
        example="btc_usd",
    ),
    start_date: Optional[str] = Query(
        None,
        description="Start date (ISO 8601 or Unix timestamp)",
        example="2024-01-01T00:00:00",
    ),
    end_date: Optional[str] = Query(
        None,
        description="End date (ISO 8601 or Unix timestamp)",
        example="2024-01-31T23:59:59",
    ),
    service: PriceService = Depends(get_price_service),
) -> List[PriceResponse]:
    """
    Get prices for a ticker within a date range.
    
    Args:
        ticker: Cryptocurrency ticker
        start_date: Start date (optional)
        end_date: End date (optional)
        service: Price service dependency
    
    Returns:
        List of price records within the date range
    
    Raises:
        HTTPException: If parameters are invalid or retrieval fails
    """
    if not ticker:
        raise HTTPException(
            status_code=400,
            detail="Ticker parameter is required",
        )
    
    # Validate and convert dates using Pydantic
    try:
        filter_params = PriceFilter(
            ticker=ticker,
            start_date=start_date,
            end_date=end_date,
        )
    except ValueError as e:
        raise HTTPException(
            status_code=400,
            detail=str(e),
        )
    
    try:
        prices = await service.get_prices_by_date_range(
            ticker=filter_params.ticker,
            start_timestamp=filter_params.start_date,
            end_timestamp=filter_params.end_date,
        )
        
        if not prices:
            raise HTTPException(
                status_code=404,
                detail=(
                    f"No prices found for ticker: {filter_params.ticker} "
                    f"in the specified date range"
                ),
            )
        
        logger.info(
            f"Retrieved {len(prices)} prices for ticker: {filter_params.ticker} "
            f"(start: {filter_params.start_date}, end: {filter_params.end_date})"
        )
        return prices
    
    except PriceServiceError as e:
        logger.error(f"Service error: {e}")
        raise HTTPException(
            status_code=500,
            detail="Failed to retrieve prices",
        )
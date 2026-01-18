"""Celery tasks for fetching cryptocurrency prices."""
import asyncio
import logging
from typing import List, Tuple

from app.tasks.celery_app import celery_app
from app.config import get_settings
from app.services.deribit_client import DeribitClient, DeribitClientError
from app.services.price_service import PriceService
from app.repositories.price_repository import PriceRepository
from app.infrastructure.database import async_session_factory

logger = logging.getLogger(__name__)

settings = get_settings()

# Cryptocurrency tickers to fetch
TICKERS = [
    ("BTC", "btc_usd"),
    ("ETH", "eth_usd"),
]


async def _fetch_and_save_single_price(
    currency: str,
    ticker: str,
    client: DeribitClient,
) -> Tuple[str, bool, str]:
    """
    Fetch and save a single cryptocurrency price.
    
    Args:
        currency: Currency code (e.g., 'BTC')
        ticker: Ticker format (e.g., 'btc_usd')
        client: Deribit client instance
    
    Returns:
        Tuple of (ticker, success, message)
    """
    try:
        # Fetch price from Deribit
        price = await client.get_index_price(currency)
        
        # Save to database
        async with async_session_factory() as session:
            repository = PriceRepository(session)
            service = PriceService(repository)
            
            await service.save_price(
                ticker=ticker,
                price=price,
            )
        
        logger.info(f"Successfully saved {ticker} price: {price}")
        return (ticker, True, f"Price saved: {price}")
    
    except DeribitClientError as e:
        error_msg = f"Failed to fetch {ticker}: {e}"
        logger.error(error_msg)
        return (ticker, False, error_msg)
    
    except Exception as e:
        error_msg = f"Unexpected error for {ticker}: {e}"
        logger.error(error_msg)
        return (ticker, False, error_msg)


async def _fetch_and_save_all_prices() -> List[Tuple[str, bool, str]]:
    """
    Fetch and save prices for all configured cryptocurrencies.
    
    Returns:
        List of results for each ticker
    """
    results = []
    
    async with DeribitClient(settings.deribit_api_url) as client:
        tasks = [
            _fetch_and_save_single_price(currency, ticker, client)
            for currency, ticker in TICKERS
        ]
        
        results = await asyncio.gather(*tasks, return_exceptions=False)
    
    return results


@celery_app.task(
    name="app.tasks.price_tasks.fetch_and_save_prices",
    bind=True,
    max_retries=3,
    default_retry_delay=60,
)
def fetch_and_save_prices(self) -> dict:
    """
    Celery task to fetch and save cryptocurrency prices.
    
    This task runs every minute and fetches current index prices
    for BTC and ETH from Deribit, then saves them to the database.
    
    Returns:
        Dictionary with task results
    """
    logger.info("Starting price fetch task")
    
    try:
        # Run async function in event loop
        results = asyncio.run(_fetch_and_save_all_prices())
        
        # Prepare response
        success_count = sum(1 for _, success, _ in results if success)
        failed_count = len(results) - success_count
        
        response = {
            "status": "completed",
            "total": len(results),
            "successful": success_count,
            "failed": failed_count,
            "details": [
                {
                    "ticker": ticker,
                    "success": success,
                    "message": message,
                }
                for ticker, success, message in results
            ],
        }
        
        if failed_count > 0:
            logger.warning(
                f"Task completed with {failed_count} failures: {response}"
            )
        else:
            logger.info(f"Task completed successfully: {response}")
        
        return response
    
    except Exception as e:
        error_msg = f"Task failed with exception: {e}"
        logger.error(error_msg)
        
        # Retry the task
        try:
            raise self.retry(exc=e)
        except self.MaxRetriesExceededError:
            logger.error(f"Max retries exceeded for task: {e}")
            return {
                "status": "failed",
                "error": str(e),
            }
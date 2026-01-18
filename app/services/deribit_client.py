"""Deribit API client."""
import aiohttp
import logging
from typing import Optional

logger = logging.getLogger(__name__)


class DeribitClientError(Exception):
    """Base exception for Deribit client errors."""
    pass


class DeribitClient:
    """Asynchronous client for Deribit API."""
    
    def __init__(self, api_url: str):
        """
        Initialize Deribit client.
        
        Args:
            api_url: Base URL for Deribit API
        """
        self._api_url = api_url.rstrip('/')
        self._session: Optional[aiohttp.ClientSession] = None
    
    async def _get_session(self) -> aiohttp.ClientSession:
        """
        Get or create aiohttp session.
        
        Returns:
            ClientSession instance
        """
        if self._session is None or self._session.closed:
            timeout = aiohttp.ClientTimeout(total=30)
            self._session = aiohttp.ClientSession(timeout=timeout)
        return self._session
    
    async def close(self) -> None:
        """Close the client session."""
        if self._session and not self._session.closed:
            await self._session.close()
            logger.debug("Deribit client session closed")
    
    async def get_index_price(self, currency: str) -> float:
        """
        Get index price for a currency.
        
        Args:
            currency: Currency code (e.g., 'BTC' or 'ETH')
        
        Returns:
            Index price as float
        
        Raises:
            DeribitClientError: If request fails or response is invalid
        """
        url = f"{self._api_url}/public/get_index_price"
        params = {"index_name": f"{currency.lower()}_usd"}
        
        try:
            session = await self._get_session()
            
            async with session.get(url, params=params) as response:
                if response.status != 200:
                    error_text = await response.text()
                    raise DeribitClientError(
                        f"Deribit API returned status {response.status}: {error_text}"
                    )
                
                data = await response.json()
                
                if "result" not in data:
                    raise DeribitClientError(
                        f"Invalid response format: {data}"
                    )
                
                result = data["result"]
                
                if "index_price" not in result:
                    raise DeribitClientError(
                        f"Index price not found in response: {result}"
                    )
                
                index_price = float(result["index_price"])
                
                logger.info(
                    f"Retrieved index price for {currency.upper()}: {index_price}"
                )
                
                return index_price
        
        except aiohttp.ClientError as e:
            error_msg = f"Network error while fetching {currency} index price: {e}"
            logger.error(error_msg)
            raise DeribitClientError(error_msg) from e
        
        except (KeyError, ValueError, TypeError) as e:
            error_msg = f"Error parsing {currency} index price response: {e}"
            logger.error(error_msg)
            raise DeribitClientError(error_msg) from e
    
    async def __aenter__(self):
        """Context manager entry."""
        return self
    
    async def __aexit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit."""
        await self.close()
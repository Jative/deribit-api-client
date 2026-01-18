"""Pydantic schemas for data validation."""
from pydantic import BaseModel, Field, validator
from typing import Optional
from datetime import datetime


class PriceBase(BaseModel):
    """Base price schema."""
    
    ticker: str = Field(..., description="Cryptocurrency ticker (e.g., btc_usd)")
    price: float = Field(..., gt=0, description="Price in USD")
    timestamp: int = Field(..., description="Unix timestamp")


class PriceCreate(PriceBase):
    """Schema for creating a price record."""
    
    @validator('ticker')
    def validate_ticker(cls, v: str) -> str:
        """Validate ticker format."""
        allowed_tickers = ['btc_usd', 'eth_usd']
        if v.lower() not in allowed_tickers:
            raise ValueError(f"Ticker must be one of {allowed_tickers}")
        return v.lower()


class PriceResponse(PriceBase):
    """Schema for price response."""
    
    id: int = Field(..., description="Unique identifier")
    
    class Config:
        from_attributes = True


class PriceFilter(BaseModel):
    """Schema for filtering prices."""
    
    ticker: str = Field(..., description="Cryptocurrency ticker")
    start_date: Optional[str] = Field(None, description="Start date (ISO or Unix timestamp)")
    end_date: Optional[str] = Field(None, description="End date (ISO or Unix timestamp)")
    
    @validator('ticker')
    def validate_ticker(cls, v: str) -> str:
        """Validate ticker format."""
        allowed_tickers = ['btc_usd', 'eth_usd']
        if v.lower() not in allowed_tickers:
            raise ValueError(f"Ticker must be one of {allowed_tickers}")
        return v.lower()
    
    @validator('start_date', 'end_date')
    def validate_date(cls, v: Optional[str]) -> Optional[int]:
        """Convert date to Unix timestamp."""
        if v is None:
            return None
        
        # Try to parse as Unix timestamp
        try:
            timestamp = int(v)
            if timestamp < 0:
                raise ValueError("Timestamp cannot be negative")
            return timestamp
        except ValueError:
            pass
        
        # Try to parse as ISO datetime
        try:
            dt = datetime.fromisoformat(v.replace('Z', '+00:00'))
            return int(dt.timestamp())
        except (ValueError, AttributeError):
            raise ValueError(
                "Date must be in ISO 8601 format or Unix timestamp"
            )


class DeribitIndexPrice(BaseModel):
    """Schema for Deribit index price response."""
    
    index_price: float = Field(..., alias="index_price")
    
    class Config:
        populate_by_name = True
"""Domain models."""
from sqlalchemy import Column, Integer, String, Float, BigInteger, Index
from sqlalchemy.ext.declarative import declarative_base

Base = declarative_base()


class CryptoPrice(Base):
    """Cryptocurrency price model."""
    
    __tablename__ = "crypto_prices"
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    ticker = Column(String(50), nullable=False, index=True)
    price = Column(Float, nullable=False)
    timestamp = Column(BigInteger, nullable=False, index=True)
    
    # Composite index for efficient queries
    __table_args__ = (
        Index('idx_ticker_timestamp', 'ticker', 'timestamp'),
    )
    
    def __repr__(self) -> str:
        """String representation."""
        return (
            f"<CryptoPrice(id={self.id}, ticker='{self.ticker}', "
            f"price={self.price}, timestamp={self.timestamp})>"
        )
"""Application configuration."""
from pydantic_settings import BaseSettings
from typing import Optional


class Settings(BaseSettings):
    """Application settings."""
    
    # Database settings
    db_host: str = "localhost"
    db_port: int = 5432
    db_user: str = "crypto_user"
    db_password: str = "crypto_password"
    db_name: str = "crypto_db"
    
    # Redis settings
    redis_url: str = "redis://localhost:6379/0"
    
    # Deribit API settings
    deribit_api_url: str = "https://www.deribit.com/api/v2"
    
    # Application settings
    log_level: str = "INFO"
    
    @property
    def database_url(self) -> str:
        """Construct database URL."""
        return (
            f"postgresql+asyncpg://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )
    
    @property
    def sync_database_url(self) -> str:
        """Construct sync database URL for Alembic."""
        return (
            f"postgresql://{self.db_user}:{self.db_password}"
            f"@{self.db_host}:{self.db_port}/{self.db_name}"
        )
    
    class Config:
        env_file = ".env"
        case_sensitive = False


def get_settings() -> Settings:
    """Get application settings."""
    return Settings()
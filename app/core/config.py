"""Application configuration management."""
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """Application settings loaded from environment variables."""
    
    # Apify configuration
    apify_api_key: str
    apify_actor_id: str = "apify/instagram-scraper"
    
    # Database
    database_url: str = "sqlite:///./jobs.db"
    
    # Server
    host: str = "0.0.0.0"
    port: int = 8000
    debug: bool = False
    
    # Application
    app_name: str = "Instagram Scraper API"
    
    # Scraping limits
    max_scraping_timeout: int = 300
    max_results_limit: int = 100
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


# Singleton settings instance
settings = Settings()

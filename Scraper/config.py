"""
Configuration and settings for the stock data workflow.
Defines update frequencies, data sources, and collection parameters.
"""

from dataclasses import dataclass
from typing import Dict

@dataclass
class DataTypeConfig:
    """Configuration for each data type."""
    name: str
    update_frequency_hours: int
    enabled: bool = True
    retry_on_failure: bool = True
    max_retries: int = 3


class Config:
    """Global configuration for stock data collection."""

    # Update frequencies (in hours) - how often each data type should be refreshed
    DATA_FREQUENCIES: Dict[str, DataTypeConfig] = {
        'price': DataTypeConfig('price', 24, enabled=True),  # Daily
        'fundamentals': DataTypeConfig('fundamentals', 168, enabled=True),  # Weekly
        'technicals': DataTypeConfig('technicals', 24, enabled=True),  # Daily (calculated from prices)
        'analyst': DataTypeConfig('analyst', 168, enabled=True),  # Weekly
    }

    # Rate limiting
    # NOTE: If you get 429 errors, increase this value
    # Default 1 second may be too fast for free yfinance access
    # Increase to 2-3 seconds if you're rate limited
    RATE_LIMIT_DELAY = 3  # seconds between API calls to avoid throttling
    BATCH_SIZE = 10  # number of tickers to process before a checkpoint

    # Data retention
    KEEP_ALL_PRICE_HISTORY = True  # Keep all historical prices
    MIN_PRICE_DATA_YEARS = 5  # Minimum years of price data to maintain

    # Retry strategy
    # If you're getting rate limited (429), these help with retries
    MAX_RETRIES = 3
    RETRY_DELAY = 5  # seconds between retries
    
    # Rate limit handling
    # If getting 429 errors, the enhanced collector will:
    # 1. Retry with exponential backoff (30s, 60s, 120s)
    # 2. Try alternative yfinance methods (yf.download vs Ticker.history)
    # 3. Fall back to Alpha Vantage if API key is set
    ENABLE_RATE_LIMIT_RECOVERY = True  # Auto-recover from 429 errors

    # Data quality
    MIN_VOLUME_FOR_VALID_DATA = 0  # Minimum volume to consider a price point valid
    SKIP_DELISTED_SYMBOLS = True

    # API Keys (for alternative/fallback data sources)
    # Get free API keys from:
    # - Alpha Vantage: https://www.alphavantage.co/api (free tier: 5 calls/min)
    # - Financial Modeling Prep: https://site.financialmodelingprep.com/developer/docs (free tier available)
    ALPHA_VANTAGE_API_KEY = "2OA1TYSA5QIJGS3A"  # Set if using Alpha Vantage as fallback
    FMP_API_KEY = None  # Set if using Financial Modeling Prep

    # Feature flags
    CALCULATE_TECHNICALS = True
    FETCH_ANALYST_DATA = True
    VALIDATE_DATA_QUALITY = True

    @classmethod
    def get_frequency_hours(cls, data_type: str) -> int:
        """Get update frequency in hours for a data type."""
        config = cls.DATA_FREQUENCIES.get(data_type)
        return config.update_frequency_hours if config else 24

    @classmethod
    def is_enabled(cls, data_type: str) -> bool:
        """Check if a data type collection is enabled."""
        config = cls.DATA_FREQUENCIES.get(data_type)
        return config.enabled if config else False

    @classmethod
    def should_retry(cls, data_type: str) -> bool:
        """Check if we should retry on failure for this data type."""
        config = cls.DATA_FREQUENCIES.get(data_type)
        return config.retry_on_failure if config else False

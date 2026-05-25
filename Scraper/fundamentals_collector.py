"""
Fundamentals data collector - gathers company financial metrics.
Collects PE ratio, market cap, dividend yield, EPS, and other key metrics.
"""

import yfinance as yf
import pandas as pd
import logging
from typing import Dict, Any

from database import insert_fundamentals, update_metadata
from config import Config

logger = logging.getLogger(__name__)


def extract_fundamentals_from_yfinance(ticker) -> Dict[str, Any]:
    """
    Extract fundamental metrics from yfinance Ticker.info.
    
    Args:
        ticker: Stock ticker symbol
    
    Returns:
        Dictionary with fundamental metrics
    """
    try:
        logger.info(f"Fetching fundamentals for {ticker}")
        stock = yf.Ticker(ticker)
        info = stock.info
        
        fundamentals = {
            'market_cap': info.get('marketCap'),
            'pe_ratio': info.get('trailingPE'),
            'dividend_yield': info.get('dividendYield'),
            'eps': info.get('trailingEps'),
            'earnings_date': info.get('earningsDate'),
            'revenue': info.get('totalRevenue'),
            'profit_margin': info.get('profitMargins'),
            'debt_to_equity': info.get('debtToEquity'),
            'roe': info.get('returnOnEquity'),
            'current_ratio': info.get('currentRatio'),
            'fifty_two_week_high': info.get('fiftyTwoWeekHigh'),
            'fifty_two_week_low': info.get('fiftyTwoWeekLow'),
            'avg_volume': info.get('averageVolume'),
        }
        
        # Remove None values
        fundamentals = {k: v for k, v in fundamentals.items() if v is not None}
        
        logger.info(f"Extracted {len(fundamentals)} fundamental metrics for {ticker}")
        return fundamentals
        
    except Exception as e:
        logger.error(f"Error extracting fundamentals for {ticker}: {e}")
        return {}


def get_additional_metrics(ticker) -> Dict[str, Any]:
    """
    Attempt to get additional metrics from alternative sources if available.
    This is a fallback for data not available from yfinance.
    
    Args:
        ticker: Stock ticker symbol
    
    Returns:
        Dictionary with additional metrics
    """
    try:
        # This is a placeholder for future integration with alternative APIs
        # (Alpha Vantage, Financial Modeling Prep, etc.)
        additional = {}
        
        # Could add code here to fetch from other sources
        # if Config.ALPHA_VANTAGE_API_KEY or Config.FMP_API_KEY
        
        return additional
        
    except Exception as e:
        logger.warning(f"Could not fetch additional metrics for {ticker}: {e}")
        return {}


def collect_fundamentals(ticker):
    """
    Collect and store fundamental data for a ticker.
    
    Args:
        ticker: Stock ticker symbol
    
    Returns:
        Tuple of (success: bool, metrics_count: int)
    """
    try:
        # Get fundamentals from yfinance
        fundamentals = extract_fundamentals_from_yfinance(ticker)
        
        if not fundamentals:
            logger.warning(f"No fundamental data found for {ticker}")
            update_metadata(ticker, 'fundamentals', status='no_data', frequency='weekly')
            return True, 0
        
        # Try to get additional metrics from other sources
        additional = get_additional_metrics(ticker)
        fundamentals.update(additional)
        
        # Store in database
        insert_fundamentals(ticker, fundamentals)
        
        # Update metadata
        update_metadata(ticker, 'fundamentals', status='success', frequency='weekly')
        
        logger.info(f"Successfully collected fundamentals for {ticker}: {len(fundamentals)} metrics")
        return True, len(fundamentals)
        
    except Exception as e:
        logger.error(f"Failed to collect fundamentals for {ticker}: {e}")
        update_metadata(ticker, 'fundamentals', status='error', error_message=str(e), frequency='weekly')
        return False, 0


def collect_fundamentals_batch(tickers, rate_limit_delay=None):
    """
    Collect fundamental data for multiple tickers.
    
    Args:
        tickers: List of ticker symbols
        rate_limit_delay: Delay in seconds between API calls
    
    Returns:
        Dict with collection results
    """
    if rate_limit_delay is None:
        rate_limit_delay = Config.RATE_LIMIT_DELAY
    
    import time
    
    results = {
        'total': len(tickers),
        'successful': 0,
        'failed': 0,
        'metrics_collected': 0,
        'failed_tickers': []
    }
    
    for i, ticker in enumerate(tickers):
        logger.info(f"Processing {i+1}/{len(tickers)}: {ticker}")
        
        success, metrics = collect_fundamentals(ticker)
        
        if success:
            results['successful'] += 1
            results['metrics_collected'] += metrics
        else:
            results['failed'] += 1
            results['failed_tickers'].append(ticker)
        
        # Rate limiting
        if i < len(tickers) - 1:
            time.sleep(rate_limit_delay)
    
    logger.info(f"Fundamentals collection batch complete: {results['successful']}/{results['total']} successful")
    return results


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Test with a single ticker
    success, count = collect_fundamentals('AAPL')
    logger.info(f"Result: success={success}, metrics={count}")

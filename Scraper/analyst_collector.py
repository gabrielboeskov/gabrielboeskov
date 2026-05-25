"""
Analyst data collector - gathers recommendations and analyst ratings.
Collects target prices, buy/hold/sell ratios, and consensus recommendations.
"""

import yfinance as yf
import logging
from typing import Dict, Any
import time

from database import insert_analyst_data, update_metadata
from config import Config

logger = logging.getLogger(__name__)


def extract_analyst_data_from_yfinance(ticker) -> Dict[str, Any]:
    """
    Extract analyst data from yfinance Ticker.info.
    
    Args:
        ticker: Stock ticker symbol
    
    Returns:
        Dictionary with analyst metrics
    """
    try:
        logger.info(f"Fetching analyst data for {ticker}")
        stock = yf.Ticker(ticker)
        info = stock.info
        
        analyst_data = {
            'recommendation_rating': info.get('recommendationKey'),  # 'strong_buy', 'buy', 'hold', 'sell', etc.
            'number_of_analysts': info.get('numberOfAnalysts'),
            'target_price': info.get('targetMeanPrice'),
            'number_of_buy': info.get('recommendationKey'),  # Note: yfinance limited analyst breakdown
            'number_of_hold': None,
            'number_of_sell': None,
        }
        
        # Remove None values
        analyst_data = {k: v for k, v in analyst_data.items() if v is not None}
        
        logger.info(f"Extracted analyst data for {ticker}")
        return analyst_data
        
    except Exception as e:
        logger.error(f"Error extracting analyst data for {ticker}: {e}")
        return {}


def get_analyst_breakdown(ticker) -> Dict[str, Any]:
    """
    Attempt to get detailed analyst breakdown from alternative sources.
    This is a fallback since yfinance has limited analyst data.
    
    Args:
        ticker: Stock ticker symbol
    
    Returns:
        Dictionary with analyst breakdown
    """
    try:
        # Placeholder for integration with APIs that provide detailed analyst breakdown
        # Could use: Seeking Alpha, Benzinga, TradingView, etc.
        # For now, we're limited to what yfinance provides
        
        breakdown = {}
        
        # Future integration points:
        # if Config.BENZINGA_API_KEY:
        #     breakdown = fetch_from_benzinga(ticker)
        
        return breakdown
        
    except Exception as e:
        logger.warning(f"Could not fetch analyst breakdown for {ticker}: {e}")
        return {}


def collect_analyst_data(ticker):
    """
    Collect and store analyst data for a ticker.
    
    Args:
        ticker: Stock ticker symbol
    
    Returns:
        Tuple of (success: bool, metrics_count: int)
    """
    try:
        # Get analyst data from yfinance
        analyst_data = extract_analyst_data_from_yfinance(ticker)
        
        if not analyst_data:
            logger.warning(f"No analyst data found for {ticker}")
            update_metadata(ticker, 'analyst', status='no_data', frequency='weekly')
            return True, 0
        
        # Try to get breakdown from alternative sources
        breakdown = get_analyst_breakdown(ticker)
        analyst_data.update(breakdown)
        
        # Store in database
        insert_analyst_data(ticker, analyst_data)
        
        # Update metadata
        update_metadata(ticker, 'analyst', status='success', frequency='weekly')
        
        logger.info(f"Successfully collected analyst data for {ticker}: {len(analyst_data)} metrics")
        return True, len(analyst_data)
        
    except Exception as e:
        logger.error(f"Failed to collect analyst data for {ticker}: {e}")
        update_metadata(ticker, 'analyst', status='error', error_message=str(e), frequency='weekly')
        return False, 0


def collect_analyst_batch(tickers, rate_limit_delay=None):
    """
    Collect analyst data for multiple tickers.
    
    Args:
        tickers: List of ticker symbols
        rate_limit_delay: Delay in seconds between API calls
    
    Returns:
        Dict with collection results
    """
    if rate_limit_delay is None:
        rate_limit_delay = Config.RATE_LIMIT_DELAY
    
    results = {
        'total': len(tickers),
        'successful': 0,
        'failed': 0,
        'metrics_collected': 0,
        'failed_tickers': []
    }
    
    for i, ticker in enumerate(tickers):
        logger.info(f"Processing {i+1}/{len(tickers)}: {ticker}")
        
        success, metrics = collect_analyst_data(ticker)
        
        if success:
            results['successful'] += 1
            results['metrics_collected'] += metrics
        else:
            results['failed'] += 1
            results['failed_tickers'].append(ticker)
        
        # Rate limiting
        if i < len(tickers) - 1:
            time.sleep(rate_limit_delay)
    
    logger.info(f"Analyst data collection batch complete: {results['successful']}/{results['total']} successful")
    return results


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Test with a single ticker
    success, count = collect_analyst_data('AAPL')
    logger.info(f"Result: success={success}, metrics={count}")

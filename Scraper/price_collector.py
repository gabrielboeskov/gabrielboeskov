"""
Enhanced price data collector with alternative sources and rate limit handling.
Includes fallback data sources if yfinance is blocked.
"""

import yfinance as yf
import pandas as pd
import logging
import requests
from datetime import datetime, timedelta
import time
from typing import Optional

from database import (
    insert_price_data, 
    update_metadata, 
    get_latest_price_date,
    get_connection
)
from config import Config

logger = logging.getLogger(__name__)


class RateLimitError(Exception):
    """Raised when API returns 429 Too Many Requests."""
    pass


def get_stock_price_data_yfinance(ticker, period='max', interval='1d', auto_adjust=True):
    """
    Download stock price data from yfinance.
    Detects 429 rate limiting errors.
    """
    try:
        logger.info(f"Fetching price data for {ticker} from yfinance")
        stock = yf.Ticker(ticker)
        df = stock.history(period=period, interval=interval, auto_adjust=auto_adjust)
        
        if df.empty:
            logger.warning(f"No price data found for {ticker}")
            return None
        
        df.reset_index(inplace=True)
        
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'])
        
        logger.info(f"Retrieved {len(df)} price records for {ticker} from yfinance")
        return df
        
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            logger.error(f"ERROR 429 (Rate Limited): yfinance blocked request for {ticker}")
            raise RateLimitError(f"Rate limited by yfinance for {ticker}") from e
        else:
            logger.error(f"HTTP Error {e.response.status_code} for {ticker}: {e}")
            raise
    except Exception as e:
        logger.error(f"Error fetching price data for {ticker}: {e}")
        return None


def get_stock_price_data_alternative(ticker):
    """
    Fallback: Fetch data from alternative source (Alpha Vantage API).
    Requires API key in config.
    """
    api_key = Config.ALPHA_VANTAGE_API_KEY
    
    if not api_key:
        logger.debug(f"Alpha Vantage API key not configured, skipping for {ticker}")
        return None
    
    try:
        logger.info(f"Fetching price data for {ticker} from Alpha Vantage (fallback)")
        
        # Alpha Vantage endpoint
        url = "https://www.alphavantage.co/query"
        params = {
            'function': 'TIME_SERIES_DAILY_ADJUSTED',
            'symbol': ticker,
            'apikey': api_key,
            'outputsize': 'full'
        }
        
        response = requests.get(url, params=params, timeout=10)
        data = response.json()
        
        if 'Error Message' in data:
            logger.warning(f"Alpha Vantage error for {ticker}: {data['Error Message']}")
            return None
        
        if 'Time Series (Daily)' not in data:
            logger.warning(f"No time series data from Alpha Vantage for {ticker}")
            return None
        
        time_series = data['Time Series (Daily)']
        records = []
        
        for date_str, daily_data in time_series.items():
            records.append({
                'Date': pd.to_datetime(date_str),
                'Open': float(daily_data.get('1. open', 0)),
                'High': float(daily_data.get('2. high', 0)),
                'Low': float(daily_data.get('3. low', 0)),
                'Close': float(daily_data.get('4. close', 0)),
                'Volume': int(float(daily_data.get('6. volume', 0))),
                'Adj Close': float(daily_data.get('5. adjusted close', 0))
            })
        
        df = pd.DataFrame(records)
        df = df.sort_values('Date').reset_index(drop=True)
        
        logger.info(f"Retrieved {len(df)} price records for {ticker} from Alpha Vantage")
        return df
        
    except Exception as e:
        logger.error(f"Error fetching from Alpha Vantage for {ticker}: {e}")
        return None


def get_stock_price_data_yfinance_download(ticker):
    """
    Alternative yfinance approach using yf.download() instead of Ticker.history().
    Sometimes this works when Ticker() is rate limited.
    """
    try:
        logger.info(f"Fetching price data for {ticker} using yfinance.download()")
        
        df = yf.download(ticker, progress=False, period='max')
        
        if df.empty:
            logger.warning(f"No data from yfinance.download for {ticker}")
            return None
        
        df.reset_index(inplace=True)
        
        if 'Date' in df.columns:
            df['Date'] = pd.to_datetime(df['Date'])
        
        logger.info(f"Retrieved {len(df)} price records for {ticker} using yfinance.download")
        return df
        
    except requests.exceptions.HTTPError as e:
        if e.response.status_code == 429:
            logger.error(f"ERROR 429 (Rate Limited): yfinance.download also blocked for {ticker}")
            raise RateLimitError(f"Rate limited by yfinance.download for {ticker}") from e
        else:
            raise
    except Exception as e:
        logger.error(f"Error with yfinance.download for {ticker}: {e}")
        return None


def get_stock_price_data(ticker, period='max', interval='1d', retry_fallback=True):
    """
    Get price data with automatic fallback on rate limiting.
    
    Tries in order:
    1. yfinance Ticker.history()
    2. yfinance.download() (if #1 fails with 429)
    3. Alpha Vantage (if configured)
    """
    # Try primary method
    try:
        return get_stock_price_data_yfinance(ticker, period=period, interval=interval)
    except RateLimitError as e:
        logger.warning(f"Primary yfinance method blocked for {ticker}, trying alternatives...")
        
        if not retry_fallback:
            raise
    
    # Try alternative yfinance method
    try:
        df = get_stock_price_data_yfinance_download(ticker)
        if df is not None:
            return df
    except RateLimitError:
        logger.warning(f"yfinance.download also rate limited for {ticker}")
    
    # Try Alpha Vantage
    df = get_stock_price_data_alternative(ticker)
    if df is not None:
        return df
    
    logger.error(f"All data sources exhausted for {ticker}")
    return None


def get_incremental_price_data(ticker, interval='1d'):
    """
    Get only new price data since the last update.
    """
    try:
        latest_date = get_latest_price_date(ticker)
        
        if latest_date:
            last_date = datetime.strptime(latest_date, '%Y-%m-%d')
            days_since = (datetime.now() - last_date).days
            
            if days_since <= 0:
                logger.info(f"Price data for {ticker} is current, skipping")
                return None
            
            logger.info(f"Fetching incremental price data for {ticker} (since {latest_date})")
            
            try:
                return get_stock_price_data_yfinance(ticker, period='max', interval=interval)
            except RateLimitError:
                logger.warning("Rate limited, trying fallback methods...")
                return get_stock_price_data(ticker, retry_fallback=True)
        else:
            logger.info(f"No previous price data for {ticker}, fetching full history")
            return get_stock_price_data(ticker, retry_fallback=True)
            
    except Exception as e:
        logger.error(f"Error fetching incremental price data for {ticker}: {e}")
        return None


def collect_price_data(ticker, full_refresh=False, max_retries=3):
    """
    Collect and store price data with retry logic.
    """
    for attempt in range(max_retries):
        try:
            logger.info(f"Collecting price data for {ticker} (attempt {attempt+1}/{max_retries})")
            
            if full_refresh:
                df = get_stock_price_data(ticker)
            else:
                df = get_incremental_price_data(ticker)
            
            if df is None or df.empty:
                logger.info(f"No new price data to insert for {ticker}")
                update_metadata(ticker, 'price', status='success', frequency='daily')
                return True, 0
            
            insert_price_data(ticker, df)
            update_metadata(ticker, 'price', status='success', frequency='daily')
            
            logger.info(f"Successfully collected price data for {ticker}: {len(df)} records")
            return True, len(df)
            
        except RateLimitError as e:
            error_msg = str(e)
            logger.warning(f"Rate limited for {ticker} (attempt {attempt+1}): {error_msg}")
            
            if attempt < max_retries - 1:
                # Exponential backoff: 30s, 60s, 120s
                wait_time = 30 * (2 ** attempt)
                logger.info(f"Waiting {wait_time} seconds before retry...")
                time.sleep(wait_time)
            else:
                logger.error(f"Max retries exceeded for {ticker}")
                update_metadata(ticker, 'price', status='error', error_message=error_msg, frequency='daily')
                return False, 0
                
        except Exception as e:
            logger.error(f"Failed to collect price data for {ticker}: {e}")
            update_metadata(ticker, 'price', status='error', error_message=str(e), frequency='daily')
            return False, 0
    
    return False, 0


def collect_prices_batch(tickers, full_refresh=False, rate_limit_delay=None):
    """
    Collect price data for multiple tickers with rate limiting awareness.
    """
    if rate_limit_delay is None:
        rate_limit_delay = Config.RATE_LIMIT_DELAY
    
    results = {
        'total': len(tickers),
        'successful': 0,
        'failed': 0,
        'rate_limited': 0,
        'records_inserted': 0,
        'failed_tickers': [],
        'rate_limited_tickers': []
    }
    
    for i, ticker in enumerate(tickers):
        logger.info(f"Processing {i+1}/{len(tickers)}: {ticker}")
        
        try:
            success, records = collect_price_data(ticker, full_refresh=full_refresh, max_retries=3)
            
            if success:
                results['successful'] += 1
                results['records_inserted'] += records
            else:
                results['failed'] += 1
                results['failed_tickers'].append(ticker)
        except RateLimitError:
            results['rate_limited'] += 1
            results['rate_limited_tickers'].append(ticker)
            logger.warning(f"Rate limit detected, recommend adding delays or using alternative source")
        
        if i < len(tickers) - 1:
            time.sleep(rate_limit_delay)
    
    logger.info(f"Price collection batch complete:")
    logger.info(f"  Successful: {results['successful']}/{results['total']}")
    logger.info(f"  Rate limited: {results['rate_limited']}")
    logger.info(f"  Failed: {results['failed']}")
    logger.info(f"  Records inserted: {results['records_inserted']}")
    
    return results


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    success, count = collect_price_data('AAPL', full_refresh=False)
    logger.info(f"Result: success={success}, records={count}")

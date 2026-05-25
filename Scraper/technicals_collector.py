"""
Technical indicators collector - calculates RSI, MACD, Bollinger Bands, and moving averages.
Derived from historical price data.
"""

import pandas as pd
import logging
from typing import Optional

from database import get_connection, insert_technicals, update_metadata
from config import Config

logger = logging.getLogger(__name__)


def calculate_rsi(prices, period=14):
    """
    Calculate Relative Strength Index (RSI).
    
    Args:
        prices: Series of closing prices
        period: RSI period (default 14)
    
    Returns:
        Series with RSI values
    """
    delta = prices.diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    
    rs = gain / loss
    rsi = 100 - (100 / (1 + rs))
    
    return rsi


def calculate_macd(prices, fast=12, slow=26, signal=9):
    """
    Calculate MACD (Moving Average Convergence Divergence).
    
    Args:
        prices: Series of closing prices
        fast: Fast EMA period
        slow: Slow EMA period
        signal: Signal line period
    
    Returns:
        Tuple of (MACD, Signal, Histogram) Series
    """
    ema_fast = prices.ewm(span=fast).mean()
    ema_slow = prices.ewm(span=slow).mean()
    
    macd = ema_fast - ema_slow
    signal_line = macd.ewm(span=signal).mean()
    histogram = macd - signal_line
    
    return macd, signal_line, histogram


def calculate_bollinger_bands(prices, period=20, num_std=2):
    """
    Calculate Bollinger Bands.
    
    Args:
        prices: Series of closing prices
        period: SMA period
        num_std: Number of standard deviations
    
    Returns:
        Tuple of (Upper Band, Middle Band, Lower Band) Series
    """
    middle = prices.rolling(window=period).mean()
    std = prices.rolling(window=period).std()
    
    upper = middle + (std * num_std)
    lower = middle - (std * num_std)
    
    return upper, middle, lower


def calculate_simple_moving_averages(prices):
    """
    Calculate simple moving averages (20, 50, 200).
    
    Args:
        prices: Series of closing prices
    
    Returns:
        Tuple of (SMA20, SMA50, SMA200) Series
    """
    sma_20 = prices.rolling(window=20).mean()
    sma_50 = prices.rolling(window=50).mean()
    sma_200 = prices.rolling(window=200).mean()
    
    return sma_20, sma_50, sma_200


def calculate_technicals(ticker) -> Optional[pd.DataFrame]:
    """
    Calculate all technical indicators for a ticker based on price data.
    
    Args:
        ticker: Stock ticker symbol
    
    Returns:
        DataFrame with calculated technicals or None if failed
    """
    try:
        logger.info(f"Calculating technical indicators for {ticker}")
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Get price data from database
        cursor.execute("""
            SELECT date, close FROM stock_prices
            WHERE ticker = ?
            ORDER BY date ASC
        """, (ticker,))
        
        rows = cursor.fetchall()
        conn.close()
        
        if not rows or len(rows) < 200:  # Need minimum data for long moving average
            logger.warning(f"Insufficient price data for {ticker} to calculate technicals (need at least 200 days)")
            return None
        
        # Create DataFrame from price data
        df = pd.DataFrame(rows)
        df['date'] = pd.to_datetime(df['date'])
        df = df.set_index('date').sort_index()
        
        # Calculate indicators
        logger.debug(f"Calculating RSI for {ticker}")
        rsi = calculate_rsi(df['close'])
        
        logger.debug(f"Calculating MACD for {ticker}")
        macd, macd_signal, macd_diff = calculate_macd(df['close'])
        
        logger.debug(f"Calculating Bollinger Bands for {ticker}")
        bb_upper, bb_middle, bb_lower = calculate_bollinger_bands(df['close'])
        
        logger.debug(f"Calculating Moving Averages for {ticker}")
        sma_20, sma_50, sma_200 = calculate_simple_moving_averages(df['close'])
        
        # Combine into result DataFrame
        result = pd.DataFrame({
            'Date': df.index,
            'Close': df['close'].values,
            'RSI': rsi.values,
            'MACD': macd.values,
            'MACD_Signal': macd_signal.values,
            'MACD_Diff': macd_diff.values,
            'BB_Upper': bb_upper.values,
            'BB_Middle': bb_middle.values,
            'BB_Lower': bb_lower.values,
            'SMA_20': sma_20.values,
            'SMA_50': sma_50.values,
            'SMA_200': sma_200.values,
        })
        
        # Remove rows with NaN values that resulted from calculation
        result = result.dropna()
        
        logger.info(f"Calculated technicals for {ticker}: {len(result)} records")
        return result
        
    except Exception as e:
        logger.error(f"Error calculating technicals for {ticker}: {e}")
        return None


def collect_technicals(ticker):
    """
    Collect and store technical indicators for a ticker.
    
    Args:
        ticker: Stock ticker symbol
    
    Returns:
        Tuple of (success: bool, records_inserted: int)
    """
    try:
        # Calculate technicals
        df = calculate_technicals(ticker)
        
        if df is None or df.empty:
            logger.warning(f"No technical data calculated for {ticker}")
            update_metadata(ticker, 'technicals', status='no_data', frequency='daily')
            return True, 0
        
        # Clear old technical data for this ticker and insert new
        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM stock_technicals WHERE ticker = ?", (ticker,))
        conn.commit()
        conn.close()
        
        # Insert new technical data
        insert_technicals(ticker, df)
        
        # Update metadata
        update_metadata(ticker, 'technicals', status='success', frequency='daily')
        
        logger.info(f"Successfully collected technicals for {ticker}: {len(df)} records")
        return True, len(df)
        
    except Exception as e:
        logger.error(f"Failed to collect technicals for {ticker}: {e}")
        update_metadata(ticker, 'technicals', status='error', error_message=str(e), frequency='daily')
        return False, 0


def collect_technicals_batch(tickers):
    """
    Collect technical indicators for multiple tickers.
    
    Args:
        tickers: List of ticker symbols
    
    Returns:
        Dict with collection results
    """
    results = {
        'total': len(tickers),
        'successful': 0,
        'failed': 0,
        'records_inserted': 0,
        'failed_tickers': []
    }
    
    for i, ticker in enumerate(tickers):
        logger.info(f"Processing {i+1}/{len(tickers)}: {ticker}")
        
        success, records = collect_technicals(ticker)
        
        if success:
            results['successful'] += 1
            results['records_inserted'] += records
        else:
            results['failed'] += 1
            results['failed_tickers'].append(ticker)
    
    logger.info(f"Technicals collection batch complete: {results['successful']}/{results['total']} successful")
    return results


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Test with a single ticker
    success, count = collect_technicals('AAPL')
    logger.info(f"Result: success={success}, records={count}")

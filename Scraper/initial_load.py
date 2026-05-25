"""
Initial full load workflow - downloads all stock data for S&P 500 and STOXX 600.
This is the first-time setup that gathers all historical data.
"""

import logging
import time
from pathlib import Path

from Tickers import get_sp500, get_stoxx600
from database import (
    init_database,
    insert_stock,
    get_connection
)
from price_collector import collect_prices_batch
from fundamentals_collector import collect_fundamentals_batch
from technicals_collector import collect_technicals_batch
from analyst_collector import collect_analyst_batch
from config import Config

logger = logging.getLogger(__name__)


def load_ticker_data_to_db():
    """
    Load ticker lists from Tickers.py and insert into database.
    """
    try:
        logger.info("Loading ticker data into database...")
        
        # Get S&P 500 tickers
        logger.info("Fetching S&P 500 tickers...")
        sp500_df = get_sp500()
        
        for _, row in sp500_df.iterrows():
            ticker = row['Ticker']
            name = row.get('Security', ticker)
            insert_stock(ticker, name, 'S&P 500', 'USA', sector=row.get('GICS Sector'))
        
        logger.info(f"Loaded {len(sp500_df)} S&P 500 stocks")
        
        # Get STOXX 600 tickers
        logger.info("Fetching STOXX 600 tickers...")
        stoxx600_df = get_stoxx600()
        
        for _, row in stoxx600_df.iterrows():
            ticker = row['Ticker']
            name = row.get('Name', ticker)
            insert_stock(ticker, name, 'STOXX Europe 600', 'Europe')
        
        logger.info(f"Loaded {len(stoxx600_df)} STOXX 600 stocks")
        
        return len(sp500_df) + len(stoxx600_df)
        
    except Exception as e:
        logger.error(f"Error loading ticker data: {e}")
        raise


def get_all_tickers():
    """Get all tickers from database."""
    conn = get_connection()
    cursor = conn.cursor()
    
    try:
        cursor.execute("SELECT ticker FROM stocks ORDER BY ticker")
        tickers = [row['ticker'] for row in cursor.fetchall()]
        return tickers
    finally:
        conn.close()


def run_full_load_workflow():
    """
    Execute complete full load workflow:
    1. Initialize database
    2. Load ticker data
    3. Collect price data (all historical)
    4. Collect fundamental data
    5. Collect analyst data
    6. Calculate technical indicators
    """
    
    logger.info("=" * 80)
    logger.info("STARTING FULL LOAD WORKFLOW FOR S&P 500 & STOXX 600")
    logger.info("=" * 80)
    
    start_time = time.time()
    
    try:
        # Step 1: Initialize database
        logger.info("\n[1/6] Initializing database...")
        init_database()
        logger.info("✓ Database initialized")
        
        # Step 2: Load ticker data
        logger.info("\n[2/6] Loading ticker data...")
        ticker_count = load_ticker_data_to_db()
        logger.info(f"✓ Loaded {ticker_count} stocks")
        
        # Get all tickers for collection
        all_tickers = get_all_tickers()
        logger.info(f"Found {len(all_tickers)} total tickers in database")
        
        # Step 3: Collect price data
        if Config.is_enabled('price'):
            logger.info("\n[3/6] Collecting historical price data...")
            logger.info(f"Collecting prices for {len(all_tickers)} tickers (full history)")
            price_results = collect_prices_batch(all_tickers, full_refresh=True)
            logger.info(f"✓ Price collection complete:")
            logger.info(f"  - Successful: {price_results['successful']}/{price_results['total']}")
            logger.info(f"  - Records inserted: {price_results['records_inserted']}")
            if price_results['failed_tickers']:
                logger.warning(f"  - Failed tickers: {price_results['failed_tickers'][:10]}")
        else:
            logger.info("\n[3/6] Price collection disabled in config, skipping...")
        
        # Step 4: Collect fundamental data
        if Config.is_enabled('fundamentals'):
            logger.info("\n[4/6] Collecting fundamental data...")
            logger.info(f"Collecting fundamentals for {len(all_tickers)} tickers")
            fundamental_results = collect_fundamentals_batch(all_tickers)
            logger.info(f"✓ Fundamentals collection complete:")
            logger.info(f"  - Successful: {fundamental_results['successful']}/{fundamental_results['total']}")
            logger.info(f"  - Metrics collected: {fundamental_results['metrics_collected']}")
            if fundamental_results['failed_tickers']:
                logger.warning(f"  - Failed tickers: {fundamental_results['failed_tickers'][:10]}")
        else:
            logger.info("\n[4/6] Fundamentals collection disabled in config, skipping...")
        
        # Step 5: Collect analyst data
        if Config.is_enabled('analyst'):
            logger.info("\n[5/6] Collecting analyst data...")
            logger.info(f"Collecting analyst data for {len(all_tickers)} tickers")
            analyst_results = collect_analyst_batch(all_tickers)
            logger.info(f"✓ Analyst data collection complete:")
            logger.info(f"  - Successful: {analyst_results['successful']}/{analyst_results['total']}")
            logger.info(f"  - Metrics collected: {analyst_results['metrics_collected']}")
            if analyst_results['failed_tickers']:
                logger.warning(f"  - Failed tickers: {analyst_results['failed_tickers'][:10]}")
        else:
            logger.info("\n[5/6] Analyst data collection disabled in config, skipping...")
        
        # Step 6: Calculate technical indicators
        if Config.CALCULATE_TECHNICALS:
            logger.info("\n[6/6] Calculating technical indicators...")
            logger.info(f"Calculating technicals for {len(all_tickers)} tickers")
            technical_results = collect_technicals_batch(all_tickers)
            logger.info(f"✓ Technical indicators calculation complete:")
            logger.info(f"  - Successful: {technical_results['successful']}/{technical_results['total']}")
            logger.info(f"  - Records inserted: {technical_results['records_inserted']}")
            if technical_results['failed_tickers']:
                logger.warning(f"  - Failed tickers: {technical_results['failed_tickers'][:10]}")
        else:
            logger.info("\n[6/6] Technical indicators calculation disabled in config, skipping...")
        
        # Print summary
        elapsed_time = time.time() - start_time
        hours = int(elapsed_time // 3600)
        minutes = int((elapsed_time % 3600) // 60)
        seconds = int(elapsed_time % 60)
        
        logger.info("\n" + "=" * 80)
        logger.info("FULL LOAD WORKFLOW COMPLETE")
        logger.info(f"Total time: {hours}h {minutes}m {seconds}s")
        logger.info("=" * 80)
        
    except Exception as e:
        logger.error(f"Full load workflow failed: {e}", exc_info=True)
        raise


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    run_full_load_workflow()

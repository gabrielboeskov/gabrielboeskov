"""
Incremental update workflow - updates only data that needs refreshing.
Smart scheduler that checks timestamps and only fetches stale data.
"""

import logging
import time
from datetime import datetime, timedelta

from database import (
    get_connection,
    get_tickers_needing_update,
    get_latest_price_date,
)
from price_collector import collect_prices_batch
from fundamentals_collector import collect_fundamentals_batch
from technicals_collector import collect_technicals_batch
from analyst_collector import collect_analyst_batch
from config import Config

logger = logging.getLogger(__name__)


def determine_update_schedule():
    """
    Determine which data types need updating based on config.
    
    Returns:
        Dict mapping data_type to (enabled, frequency_hours)
    """
    schedule = {}
    
    for data_type, config in Config.DATA_FREQUENCIES.items():
        if config.enabled:
            schedule[data_type] = config.update_frequency_hours
    
    return schedule


def get_stale_tickers(data_type, frequency_hours):
    """
    Get list of tickers that need updating for a specific data type.
    """
    return get_tickers_needing_update(data_type, frequency_hours)


def run_incremental_update(data_types=None):
    """
    Execute incremental update workflow - only updates stale data.
    
    Args:
        data_types: List of specific data types to update, or None for all enabled types
    
    Returns:
        Dict with overall results
    """
    
    logger.info("=" * 80)
    logger.info("STARTING INCREMENTAL UPDATE WORKFLOW")
    logger.info("=" * 80)
    
    start_time = time.time()
    overall_results = {
        'price': None,
        'fundamentals': None,
        'analyst': None,
        'technicals': None,
    }
    
    try:
        # Determine schedule
        schedule = determine_update_schedule()
        
        if data_types:
            # Filter to only requested data types
            schedule = {k: v for k, v in schedule.items() if k in data_types}
        
        if not schedule:
            logger.info("No data types enabled for update")
            return overall_results
        
        logger.info(f"Update schedule: {schedule}")
        
        # Update each data type
        step = 1
        total_steps = len(schedule)
        
        # Price data
        if 'price' in schedule:
            logger.info(f"\n[{step}/{total_steps}] Updating price data...")
            stale_tickers = get_stale_tickers('price', schedule['price'])
            
            if stale_tickers:
                logger.info(f"Found {len(stale_tickers)} tickers with stale price data")
                results = collect_prices_batch(stale_tickers, full_refresh=False)
                overall_results['price'] = results
                logger.info(f"✓ Updated {results['successful']}/{results['total']} tickers")
            else:
                logger.info("No stale price data found")
                overall_results['price'] = {'successful': 0, 'total': 0, 'failed': 0, 'records_inserted': 0}
            
            step += 1
        
        # Fundamentals
        if 'fundamentals' in schedule:
            logger.info(f"\n[{step}/{total_steps}] Updating fundamentals...")
            stale_tickers = get_stale_tickers('fundamentals', schedule['fundamentals'])
            
            if stale_tickers:
                logger.info(f"Found {len(stale_tickers)} tickers with stale fundamentals")
                results = collect_fundamentals_batch(stale_tickers)
                overall_results['fundamentals'] = results
                logger.info(f"✓ Updated {results['successful']}/{results['total']} tickers")
            else:
                logger.info("No stale fundamentals found")
                overall_results['fundamentals'] = {'successful': 0, 'total': 0, 'failed': 0, 'metrics_collected': 0}
            
            step += 1
        
        # Analyst data
        if 'analyst' in schedule:
            logger.info(f"\n[{step}/{total_steps}] Updating analyst data...")
            stale_tickers = get_stale_tickers('analyst', schedule['analyst'])
            
            if stale_tickers:
                logger.info(f"Found {len(stale_tickers)} tickers with stale analyst data")
                results = collect_analyst_batch(stale_tickers)
                overall_results['analyst'] = results
                logger.info(f"✓ Updated {results['successful']}/{results['total']} tickers")
            else:
                logger.info("No stale analyst data found")
                overall_results['analyst'] = {'successful': 0, 'total': 0, 'failed': 0, 'metrics_collected': 0}
            
            step += 1
        
        # Technical indicators (always calculated from current price data)
        if 'technicals' in schedule:
            logger.info(f"\n[{step}/{total_steps}] Updating technical indicators...")
            
            # Get tickers with recent price updates
            conn = get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT ticker FROM stocks")
            all_tickers = [row['ticker'] for row in cursor.fetchall()]
            conn.close()
            
            if all_tickers:
                logger.info(f"Calculating technicals for {len(all_tickers)} tickers")
                results = collect_technicals_batch(all_tickers)
                overall_results['technicals'] = results
                logger.info(f"✓ Calculated {results['successful']}/{results['total']} tickers")
            else:
                logger.info("No tickers found")
                overall_results['technicals'] = {'successful': 0, 'total': 0, 'failed': 0, 'records_inserted': 0}
        
        # Print summary
        elapsed_time = time.time() - start_time
        hours = int(elapsed_time // 3600)
        minutes = int((elapsed_time % 3600) // 60)
        seconds = int(elapsed_time % 60)
        
        logger.info("\n" + "=" * 80)
        logger.info("INCREMENTAL UPDATE WORKFLOW COMPLETE")
        logger.info(f"Total time: {hours}h {minutes}m {seconds}s")
        logger.info("=" * 80)
        
        return overall_results
        
    except Exception as e:
        logger.error(f"Incremental update workflow failed: {e}", exc_info=True)
        raise


def run_scheduled_update():
    """
    Run update workflow with all enabled data types.
    This is the typical scheduled update run.
    """
    return run_incremental_update()


def force_update(data_type=None):
    """
    Force update of specific data type regardless of timestamp.
    Useful for manual updates.
    
    Args:
        data_type: Specific data type to force ('price', 'fundamentals', 'analyst')
    """
    logger.info(f"Forcing update of: {data_type if data_type else 'all enabled types'}")
    return run_incremental_update(data_types=[data_type] if data_type else None)


if __name__ == "__main__":
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    
    # Run scheduled update with all enabled types
    results = run_scheduled_update()
    
    # Print results summary
    logger.info("\nResults Summary:")
    for data_type, result in results.items():
        if result:
            logger.info(f"  {data_type}: {result.get('successful', 0)}/{result.get('total', 0)} successful")

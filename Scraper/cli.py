"""
Command-line interface for stock data workflow.
Provides user-friendly commands for initial load, updates, and data management.
"""

import argparse
import logging
import sys
from pathlib import Path

from database import init_database, get_connection
from initial_load import run_full_load_workflow
from incremental_update import run_scheduled_update, force_update
from config import Config

logger = logging.getLogger(__name__)


def setup_logging(verbose=False):
    """Setup logging configuration."""
    level = logging.DEBUG if verbose else logging.INFO
    logging.basicConfig(
        level=level,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(sys.stdout),
            logging.FileHandler('stock_workflow.log')
        ]
    )


def cmd_init_db(args):
    """Initialize database."""
    logger.info("Initializing database...")
    try:
        init_database()
        logger.info("✓ Database initialized successfully")
        return 0
    except Exception as e:
        logger.error(f"Failed to initialize database: {e}")
        return 1


def cmd_full_load(args):
    """Run full initial load."""
    logger.info("Starting full load workflow...")
    try:
        run_full_load_workflow()
        logger.info("✓ Full load completed successfully")
        return 0
    except Exception as e:
        logger.error(f"Full load failed: {e}")
        return 1


def cmd_update(args):
    """Run incremental update."""
    data_type = args.data_type
    
    if data_type:
        logger.info(f"Forcing update of: {data_type}")
        force_update(data_type)
    else:
        logger.info("Running scheduled update...")
        run_scheduled_update()
    
    logger.info("✓ Update completed successfully")
    return 0


def cmd_status(args):
    """Show database status and update information."""
    try:
        conn = get_connection()
        cursor = conn.cursor()
        
        # Stock count
        cursor.execute("SELECT COUNT(*) as count FROM stocks")
        stock_count = cursor.fetchone()['count']
        
        # Price data stats
        cursor.execute("SELECT COUNT(*) as count FROM stock_prices")
        price_count = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(DISTINCT ticker) as count FROM stock_prices")
        tickers_with_prices = cursor.fetchone()['count']
        
        # Fundamentals stats
        cursor.execute("SELECT COUNT(*) as count FROM stock_fundamentals")
        fundamental_count = cursor.fetchone()['count']
        
        # Analyst stats
        cursor.execute("SELECT COUNT(*) as count FROM stock_analyst_data")
        analyst_count = cursor.fetchone()['count']
        
        # Technicals stats
        cursor.execute("SELECT COUNT(*) as count FROM stock_technicals")
        technicals_count = cursor.fetchone()['count']
        
        cursor.execute("SELECT COUNT(DISTINCT ticker) as count FROM stock_technicals")
        tickers_with_technicals = cursor.fetchone()['count']
        
        # Last updated
        cursor.execute("""
            SELECT data_type, MAX(last_updated) as last_updated 
            FROM stock_metadata 
            GROUP BY data_type
        """)
        last_updates = {row['data_type']: row['last_updated'] for row in cursor.fetchall()}
        
        conn.close()
        
        # Print status
        print("\n" + "=" * 60)
        print("DATABASE STATUS")
        print("=" * 60)
        print(f"\nTotal stocks in database: {stock_count}")
        print(f"\nPrice Data:")
        print(f"  - Total records: {price_count:,}")
        print(f"  - Tickers with data: {tickers_with_prices}")
        print(f"  - Last updated: {last_updates.get('price', 'Never')}")
        
        print(f"\nFundamental Data:")
        print(f"  - Total records: {fundamental_count}")
        print(f"  - Last updated: {last_updates.get('fundamentals', 'Never')}")
        
        print(f"\nAnalyst Data:")
        print(f"  - Total records: {analyst_count}")
        print(f"  - Last updated: {last_updates.get('analyst', 'Never')}")
        
        print(f"\nTechnical Indicators:")
        print(f"  - Total records: {technicals_count:,}")
        print(f"  - Tickers with data: {tickers_with_technicals}")
        print(f"  - Last updated: {last_updates.get('technicals', 'Never')}")
        
        print("\n" + "=" * 60 + "\n")
        return 0
        
    except Exception as e:
        logger.error(f"Failed to get status: {e}")
        return 1


def cmd_config(args):
    """Show configuration."""
    print("\n" + "=" * 60)
    print("CONFIGURATION")
    print("=" * 60)
    print("\nData Type Update Frequencies (hours):")
    for data_type, config in Config.DATA_FREQUENCIES.items():
        status = "✓ Enabled" if config.enabled else "✗ Disabled"
        print(f"  - {data_type}: {config.update_frequency_hours}h ({status})")
    
    print(f"\nRate Limiting:")
    print(f"  - Delay between API calls: {Config.RATE_LIMIT_DELAY}s")
    print(f"  - Batch size: {Config.BATCH_SIZE}")
    
    print(f"\nFeatures:")
    print(f"  - Calculate technicals: {Config.CALCULATE_TECHNICALS}")
    print(f"  - Fetch analyst data: {Config.FETCH_ANALYST_DATA}")
    print(f"  - Validate data quality: {Config.VALIDATE_DATA_QUALITY}")
    
    print("\n" + "=" * 60 + "\n")
    return 0


def cmd_export(args):
    """Export data to CSV files."""
    logger.info("Exporting data...")
    
    try:
        import pandas as pd
        from database import get_connection
        
        conn = get_connection()
        export_dir = Path("exports")
        export_dir.mkdir(exist_ok=True)
        
        # Export stocks
        stocks_df = pd.read_sql_query("SELECT * FROM stocks", conn)
        stocks_df.to_csv(export_dir / "stocks.csv", index=False)
        logger.info(f"Exported {len(stocks_df)} stocks to exports/stocks.csv")
        
        # Export latest prices (most recent for each ticker)
        prices_df = pd.read_sql_query("""
            SELECT ticker, date, open, high, low, close, volume, adj_close
            FROM stock_prices
            WHERE (ticker, date) IN (
                SELECT ticker, MAX(date) FROM stock_prices GROUP BY ticker
            )
            ORDER BY ticker
        """, conn)
        prices_df.to_csv(export_dir / "latest_prices.csv", index=False)
        logger.info(f"Exported {len(prices_df)} latest prices to exports/latest_prices.csv")
        
        # Export fundamentals
        fundamentals_df = pd.read_sql_query("SELECT * FROM stock_fundamentals", conn)
        fundamentals_df.to_csv(export_dir / "fundamentals.csv", index=False)
        logger.info(f"Exported {len(fundamentals_df)} fundamental records to exports/fundamentals.csv")
        
        # Export analyst data
        analyst_df = pd.read_sql_query("SELECT * FROM stock_analyst_data", conn)
        analyst_df.to_csv(export_dir / "analyst_data.csv", index=False)
        logger.info(f"Exported {len(analyst_df)} analyst records to exports/analyst_data.csv")
        
        conn.close()
        logger.info(f"✓ All data exported to {export_dir}/")
        return 0
        
    except Exception as e:
        logger.error(f"Export failed: {e}")
        return 1


def main():
    """Main CLI entry point."""
    parser = argparse.ArgumentParser(
        description='Stock Data & Financial Advice Workflow',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python cli.py init-db
  python cli.py full-load
  python cli.py update
  python cli.py update --force price
  python cli.py status
  python cli.py config
  python cli.py export
        """
    )
    
    parser.add_argument('-v', '--verbose', action='store_true', help='Verbose logging')
    
    subparsers = parser.add_subparsers(dest='command', help='Available commands')
    
    # init-db
    subparsers.add_parser('init-db', help='Initialize database schema')
    
    # full-load
    subparsers.add_parser('full-load', help='Run full initial load for all stocks')
    
    # update
    update_parser = subparsers.add_parser('update', help='Run incremental update')
    update_parser.add_argument(
        '--force',
        dest='data_type',
        choices=['price', 'fundamentals', 'analyst'],
        help='Force update specific data type'
    )
    
    # status
    subparsers.add_parser('status', help='Show database status')
    
    # config
    subparsers.add_parser('config', help='Show configuration')
    
    # export
    subparsers.add_parser('export', help='Export data to CSV files')
    
    args = parser.parse_args()
    
    # Setup logging
    setup_logging(args.verbose)
    
    # Route to appropriate command
    commands = {
        'init-db': cmd_init_db,
        'full-load': cmd_full_load,
        'update': cmd_update,
        'status': cmd_status,
        'config': cmd_config,
        'export': cmd_export,
    }
    
    if args.command not in commands:
        parser.print_help()
        return 1
    
    return commands[args.command](args)


if __name__ == "__main__":
    sys.exit(main())

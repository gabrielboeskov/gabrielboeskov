"""
Diagnostic and recovery script for yfinance issues.
Helps identify and fix problems with data collection.
"""

import sqlite3
import logging
import sys
from pathlib import Path

logger = logging.getLogger(__name__)


def diagnose_database():
    """Analyze database for issues."""
    db_path = Path("../data/stock_data.db")
    
    if not db_path.exists():
        print("❌ Database file not found at:", db_path)
        return False
    
    print("\n" + "=" * 80)
    print("DATABASE DIAGNOSIS")
    print("=" * 80)
    
    conn = sqlite3.connect(str(db_path))
    cursor = conn.cursor()
    
    try:
        # Check table structure
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
        tables = [row[0] for row in cursor.fetchall()]
        print(f"\n✓ Tables found: {', '.join(tables)}")
        
        # Count records
        cursor.execute("SELECT COUNT(*) FROM stocks")
        stock_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM stock_prices")
        price_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM stock_metadata")
        metadata_count = cursor.fetchone()[0]
        
        print(f"\n📊 Data Summary:")
        print(f"  Stocks: {stock_count}")
        print(f"  Price records: {price_count}")
        print(f"  Metadata records: {metadata_count}")
        
        if stock_count == 0:
            print("\n⚠️  WARNING: No stocks in database!")
            print("   Run: python cli.py full-load")
            return False
        
        if price_count == 0:
            print("\n⚠️  WARNING: No price data in database!")
            print("   This is the main issue - prices are missing.")
        
        # Check for errors
        cursor.execute("""
            SELECT status, COUNT(*) FROM stock_metadata 
            GROUP BY status
        """)
        
        print(f"\n📋 Metadata Status:")
        for status, count in cursor.fetchall():
            print(f"  {status}: {count}")
        
        # Show sample errors
        cursor.execute("""
            SELECT DISTINCT ticker, data_type, error_message 
            FROM stock_metadata 
            WHERE status = 'error' 
            LIMIT 10
        """)
        
        errors = cursor.fetchall()
        if errors:
            print(f"\n❌ Sample Errors ({len(errors)} total):")
            for ticker, data_type, error_msg in errors:
                print(f"  [{ticker}] {data_type}: {error_msg[:60]}")
        
        # Check for 429 errors specifically
        cursor.execute("""
            SELECT COUNT(*) FROM stock_metadata 
            WHERE error_message LIKE '%429%'
        """)
        rate_limit_count = cursor.fetchone()[0]
        
        if rate_limit_count > 0:
            print(f"\n⚠️  RATE LIMIT ERRORS DETECTED: {rate_limit_count}")
            print("   You are being blocked by yfinance!")
            print("   Solution: Use price_collector_enhanced.py with fallback sources")
        
        return True
        
    except Exception as e:
        print(f"❌ Error analyzing database: {e}")
        return False
    finally:
        conn.close()


def show_recovery_steps():
    """Show steps to recover from yfinance issues."""
    print("\n" + "=" * 80)
    print("RECOVERY SOLUTIONS")
    print("=" * 80)
    
    print("\n1️⃣  IF YOU GET ERROR 429 (Rate Limited):")
    print("   a) Increase delays between requests in config.py:")
    print("      Config.RATE_LIMIT_DELAY = 3  # Increase from 1 to 3")
    print("   b) Use enhanced collector with fallback sources:")
    print("      - Option A: Replace price_collector.py with price_collector_enhanced.py")
    print("      - Option B: Use Alpha Vantage API (free tier available)")
    print("      - Option C: Use yfinance with delays and retries")
    
    print("\n2️⃣  IF NO DATA AT ALL:")
    print("   a) Test yfinance first:")
    print("      python test_yfinance.py")
    print("   b) Check if tickers are valid:")
    print("      python -c \"from Scraper.Tickers import get_sp500; df = get_sp500(); print(df['Ticker'].head())\"")
    print("   c) Check network connectivity")
    
    print("\n3️⃣  IF SPECIFIC TICKERS FAIL:")
    print("   a) Some tickers may be delisted or have different symbols")
    print("   b) Check Tickers.py output for valid symbols")
    print("   c) Manually test a ticker:")
    print("      python -c \"import yfinance as yf; print(yf.Ticker('AAPL').history(period='1d'))\"")
    
    print("\n4️⃣  BEST PRACTICES TO AVOID RATE LIMITING:")
    print("   a) Increase delay between requests")
    print("   b) Don't run full load immediately after failure")
    print("   c) Use incremental updates (daily) instead of full reload")
    print("   d) Run updates at off-peak hours")
    
    print("\n5️⃣  ALTERNATIVE DATA SOURCES:")
    print("   a) Alpha Vantage (free tier: 5 API calls/min)")
    print("      - Get key from: https://www.alphavantage.co/api")
    print("      - Add to config.py: Config.ALPHA_VANTAGE_API_KEY = 'YOUR_KEY'")
    print("   b) Polygon.io (good for US stocks)")
    print("   c) IEX Cloud (comprehensive data)")
    print("   d) Twelve Data (free tier available)")


def show_configuration_tips():
    """Show configuration optimizations."""
    print("\n" + "=" * 80)
    print("CONFIGURATION TIPS")
    print("=" * 80)
    
    print("\nTo reduce rate limiting issues, edit config.py:")
    
    print("\n# Increase delay between API calls")
    print("Config.RATE_LIMIT_DELAY = 2  # seconds (default: 1)")
    
    print("\n# Reduce batch size for checkpoints")
    print("Config.BATCH_SIZE = 5  # (default: 10)")
    
    print("\n# Skip non-essential data types")
    print("Config.DATA_FREQUENCIES['analyst'].enabled = False")
    print("Config.DATA_FREQUENCIES['technicals'].enabled = False")
    
    print("\n# Add retry logic")
    print("Config.MAX_RETRIES = 5  # (default: 3)")
    
    print("\nOr use this faster incremental approach:")
    print("1. Run initial load with high delays (1-2 min per ticker)")
    print("2. Then use incremental updates (only new data, much faster)")


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    
    # Run diagnosis
    success = diagnose_database()
    
    if success:
        show_recovery_steps()
        show_configuration_tips()
    
    print("\n" + "=" * 80)
    print("NEXT STEPS")
    print("=" * 80)
    print("\n1. Run test_yfinance.py to check connectivity")
    print("2. Review error messages above")
    print("3. Apply appropriate fix from RECOVERY SOLUTIONS")
    print("4. Try collecting data for one ticker first: python -c \"from Scraper.price_collector import collect_price_data; collect_price_data('AAPL')\"")
    print("5. Once working, use: python cli.py full-load")
    print("\n")

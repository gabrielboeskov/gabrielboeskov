#!/usr/bin/env python
"""
Quick fix script for yfinance rate limiting and connectivity issues.
Run this first to diagnose and apply common fixes.
"""

import sys
import os
from pathlib import Path

def show_banner():
    print("\n" + "=" * 80)
    print("STOCK DATA WORKFLOW - QUICK FIX")
    print("=" * 80)

def test_imports():
    """Test if required packages are installed."""
    print("\n[1/5] Checking required packages...")
    try:
        import yfinance
        import pandas
        import requests
        import sqlite3
        print("✓ All required packages installed")
        return True
    except ImportError as e:
        print(f"✗ Missing package: {e}")
        print("  Run: pip install -r requirements.txt")
        return False

def test_connectivity():
    """Test internet and yfinance connectivity."""
    print("\n[2/5] Testing yfinance connectivity...")
    try:
        import requests
        import yfinance as yf
        
        # Test internet
        requests.get("https://www.google.com", timeout=3)
        print("  ✓ Internet working")
        
        # Test yfinance API
        response = requests.get("https://query1.finance.yahoo.com/v10/finance/quoteSummary/AAPL", timeout=5)
        
        if response.status_code == 429:
            print("  ✗ ERROR 429: You are rate limited by yfinance!")
            print("    → Use enhanced collector with delays")
            return "rate_limited"
        elif response.status_code == 200:
            print("  ✓ yfinance API is accessible")
            return "ok"
        else:
            print(f"  ⚠ yfinance returned status {response.status_code}")
            return "degraded"
            
    except requests.exceptions.Timeout:
        print("  ✗ Connection timeout - check internet/firewall")
        return "no_internet"
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return "error"

def check_database():
    """Check database status."""
    print("\n[3/5] Checking database...")
    try:
        import sqlite3
        db_path = Path("data/stock_data.db")
        
        if not db_path.exists():
            print(f"  ⚠ Database not found: {db_path}")
            print("    → Run: python Scraper/cli.py init-db")
            return False
        
        conn = sqlite3.connect(str(db_path))
        cursor = conn.cursor()
        
        cursor.execute("SELECT COUNT(*) FROM stocks")
        stocks = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM stock_prices")
        prices = cursor.fetchone()[0]
        
        cursor.execute("""
            SELECT COUNT(*) FROM stock_metadata 
            WHERE data_type = 'price' AND error_message LIKE '%429%'
        """)
        rate_limit_errors = cursor.fetchone()[0]
        
        conn.close()
        
        print(f"  Stocks: {stocks}")
        print(f"  Price records: {prices}")
        print(f"  Rate limit errors: {rate_limit_errors}")
        
        if stocks == 0:
            print("  ⚠ No tickers in database")
        if prices == 0:
            print("  ⚠ No price data - this is the issue!")
        if rate_limit_errors > 0:
            print(f"  ✗ {rate_limit_errors} rate limit (429) errors detected!")
            return "rate_limited"
        
        return True
        
    except Exception as e:
        print(f"  ✗ Error: {e}")
        return False

def apply_fixes(connectivity_status, db_status):
    """Apply appropriate fixes based on diagnosis."""
    print("\n[4/5] Applying fixes...")
    
    fixes_applied = []
    
    if connectivity_status == "rate_limited":
        print("\n  🔧 FIX: Enable enhanced collector with rate limit handling")
        
        old_file = Path("Scraper/price_collector.py")
        enhanced_file = Path("Scraper/price_collector_enhanced.py")
        backup_file = Path("Scraper/price_collector_backup.py")
        
        if enhanced_file.exists() and old_file.exists():
            # Backup original
            old_file.rename(backup_file)
            print(f"    ✓ Backed up original to {backup_file}")
            
            # Copy enhanced
            import shutil
            shutil.copy(enhanced_file, old_file)
            print(f"    ✓ Enabled enhanced collector with 429 handling")
            
            fixes_applied.append("enhanced_collector")
    
    if db_status == "rate_limited":
        print("\n  🔧 FIX: Clear failed collection metadata")
        try:
            import sqlite3
            conn = sqlite3.connect("data/stock_data.db")
            cursor = conn.cursor()
            
            # Keep stock data, but reset error metadata for price data
            cursor.execute("""
                DELETE FROM stock_metadata 
                WHERE data_type = 'price' AND status = 'error'
            """)
            conn.commit()
            conn.close()
            
            deleted = cursor.rowcount
            print(f"    ✓ Cleared {deleted} failed collection attempts")
            fixes_applied.append("cleared_metadata")
        except Exception as e:
            print(f"    ⚠ Could not clear metadata: {e}")
    
    # Increase delays in config
    config_file = Path("Scraper/config.py")
    if config_file.exists():
        with open(config_file, 'r') as f:
            content = f.read()
        
        if 'RATE_LIMIT_DELAY = 1' in content:
            print("\n  🔧 FIX: Increase rate limit delay in config")
            new_content = content.replace('RATE_LIMIT_DELAY = 1', 'RATE_LIMIT_DELAY = 3')
            with open(config_file, 'w') as f:
                f.write(new_content)
            print("    ✓ Increased RATE_LIMIT_DELAY from 1 to 3 seconds")
            fixes_applied.append("increased_delays")
    
    return fixes_applied

def show_next_steps(fixes_applied):
    """Show what to do next."""
    print("\n[5/5] Next steps:")
    print("\n  1. Test with a single ticker:")
    print("     python -c \"from Scraper.price_collector import collect_price_data; collect_price_data('AAPL')\"")
    
    print("\n  2. If that works, run full load:")
    print("     python Scraper/cli.py full-load")
    
    print("\n  3. Monitor logs:")
    print("     tail -f Scraper/stock_workflow.log")
    
    print("\n  4. Check status:")
    print("     python Scraper/cli.py status")
    
    if "rate_limited" not in "".join(fixes_applied):
        print("\n  ⚠ If you still get 429 errors:")
        print("     - Configure Alpha Vantage API key in Scraper/config.py")
        print("     - Or increase RATE_LIMIT_DELAY further (5-10 seconds)")

def main():
    show_banner()
    
    # Run diagnostics
    if not test_imports():
        return 1
    
    connectivity = test_connectivity()
    db_status = check_database()
    
    # Apply fixes
    if connectivity == "rate_limited" or db_status == "rate_limited":
        fixes = apply_fixes(connectivity, db_status)
        show_next_steps(fixes)
        
        print("\n" + "=" * 80)
        print("FIXES APPLIED - Ready to retry!")
        print("=" * 80 + "\n")
        return 0
    else:
        print("\n" + "=" * 80)
        print("STATUS: System appears to be working")
        print("=" * 80)
        print("\nIf you're still having issues:")
        print("  1. Read: TROUBLESHOOTING.md")
        print("  2. Run: python Scraper/diagnose.py")
        print("  3. Check logs: Scraper/stock_workflow.log")
        print("")
        return 0

if __name__ == "__main__":
    sys.exit(main())

"""
Test yfinance connectivity and diagnose issues.
"""

import yfinance as yf
import pandas as pd
import requests
from datetime import datetime

print("=" * 80)
print("YFINANCE CONNECTIVITY TEST")
print("=" * 80)

# Test 1: Basic ticker info
print("\n[Test 1] Fetching basic ticker info for AAPL...")
try:
    apple = yf.Ticker("AAPL")
    info = apple.info
    print(f"✓ Success - Got {len(info)} data fields")
    print(f"  Current price: {info.get('currentPrice', 'N/A')}")
except requests.exceptions.HTTPError as e:
    print(f"✗ HTTP Error: {e.response.status_code}")
    if e.response.status_code == 429:
        print("  ERROR 429: Rate limited by yfinance!")
except Exception as e:
    print(f"✗ Error: {type(e).__name__}: {e}")

# Test 2: Download historical data
print("\n[Test 2] Downloading historical price data for AAPL...")
try:
    apple = yf.Ticker("AAPL")
    hist = apple.history(period="1y")
    print(f"✓ Success - Got {len(hist)} days of price data")
    if len(hist) > 0:
        print(f"  Latest close: {hist['Close'].iloc[-1]:.2f}")
except requests.exceptions.HTTPError as e:
    print(f"✗ HTTP Error: {e.response.status_code}")
    if e.response.status_code == 429:
        print("  ERROR 429: Rate limited by yfinance!")
except Exception as e:
    print(f"✗ Error: {type(e).__name__}: {e}")

# Test 3: Download for multiple tickers
print("\n[Test 3] Downloading data for multiple tickers (AAPL, MSFT, GOOGL)...")
try:
    data = yf.download("AAPL MSFT GOOGL", period="1mo", progress=False)
    print(f"✓ Success - Got data for multiple tickers")
    print(f"  Shape: {data.shape}")
except requests.exceptions.HTTPError as e:
    print(f"✗ HTTP Error: {e.response.status_code}")
    if e.response.status_code == 429:
        print("  ERROR 429: Rate limited by yfinance!")
except Exception as e:
    print(f"✗ Error: {type(e).__name__}: {e}")

# Test 4: Check if we can bypass with different parameters
print("\n[Test 4] Testing alternative yfinance parameters...")
try:
    apple = yf.Ticker("AAPL")
    hist = apple.history(period="max", auto_adjust=True)
    print(f"✓ Success - Got {len(hist)} days with auto_adjust=True")
except requests.exceptions.HTTPError as e:
    print(f"✗ HTTP Error: {e.response.status_code}")
    if e.response.status_code == 429:
        print("  ERROR 429: Rate limited!")
except Exception as e:
    print(f"✗ Error: {type(e).__name__}: {e}")

# Test 5: Check internet connectivity
print("\n[Test 5] Checking internet connectivity...")
try:
    response = requests.get("https://www.google.com", timeout=5)
    print(f"✓ Internet working - Response code: {response.status_code}")
except Exception as e:
    print(f"✗ No internet: {e}")

# Test 6: Check yfinance API endpoint directly
print("\n[Test 6] Testing yfinance API endpoint directly...")
try:
    url = "https://query1.finance.yahoo.com/v10/finance/quoteSummary/AAPL"
    response = requests.get(url, timeout=5)
    print(f"✓ API accessible - Status: {response.status_code}")
    if response.status_code == 429:
        print("  WARNING: Rate limited (429)")
except Exception as e:
    print(f"✗ Error: {e}")

print("\n" + "=" * 80)
print("DIAGNOSIS SUMMARY")
print("=" * 80)

# Determine issue
print("\nPossible causes if data is missing:")
print("1. ERROR 429: yfinance is rate limiting you")
print("   → Solution: Add delays between requests, use alternative sources")
print("2. ERROR 403/401: IP blocked by yfinance")
print("   → Solution: Use proxy or alternative data source")
print("3. ERROR 500: yfinance API issues")
print("   → Solution: Wait and retry, or use alternative")
print("4. No ticker data: Ticker doesn't exist or is invalid")
print("   → Solution: Verify ticker symbols")
print("5. Network issues: Connection blocked")
print("   → Solution: Check firewall/proxy settings")

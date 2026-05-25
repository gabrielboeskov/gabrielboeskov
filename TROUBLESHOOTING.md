# Troubleshooting Guide - No Price Data Issue

## Problem
You ran `python cli.py full-load` but `stock_data.db` has no price data.

## Root Causes & Solutions

### ⚠️ CAUSE 1: Error 429 (Rate Limiting) - MOST LIKELY

**Symptoms:**
- No price data in database
- Logs show "429" errors
- yfinance blocked your requests

**Why it happens:**
- yfinance free API has rate limits (~1-2 requests per second per IP)
- If you run full load for 1,100+ stocks too quickly, you hit the limit
- yfinance then blocks your IP temporarily (hours to days)

**Solutions (in order of preference):**

#### Quick Fix: Increase Delays & Retry
1. Edit `Scraper/config.py`:
```python
Config.RATE_LIMIT_DELAY = 3  # Increase from 1 to 3 seconds
```

2. Clear old attempts (optional):
```bash
cd data
rm stock_data.db  # Start fresh
```

3. Retry with longer delays:
```bash
python cli.py init-db
python cli.py full-load
```

This will take longer (3-4 hours instead of 1) but respects rate limits.

#### Better: Use Enhanced Collector (Recommended)
The project includes `price_collector_enhanced.py` which handles 429 errors automatically.

1. Backup original:
```bash
mv Scraper/price_collector.py Scraper/price_collector_old.py
```

2. Enable enhanced version:
```bash
cp Scraper/price_collector_enhanced.py Scraper/price_collector.py
```

This version will:
- Automatically retry on 429 with exponential backoff
- Try alternative yfinance methods
- Fall back to Alpha Vantage (if configured)
- Keep trying instead of failing immediately

3. Run full load again:
```bash
python cli.py full-load
```

#### Best: Use Alternative Data Source
Get free API keys from:
- **Alpha Vantage**: https://www.alphavantage.co/api (Free, 5 calls/min)
- **Polygon.io**: https://polygon.io (Free tier available)
- **Twelve Data**: https://twelvedata.com (Free tier available)

Then add to `Scraper/config.py`:
```python
Config.ALPHA_VANTAGE_API_KEY = "YOUR_API_KEY_HERE"
```

The enhanced collector will automatically use this as fallback.

---

### ⚠️ CAUSE 2: No Tickers Loaded

**Check if tickers were loaded:**
```bash
cd Scraper
python -c "from database import get_connection; conn = get_connection(); c = conn.cursor(); c.execute('SELECT COUNT(*) FROM stocks'); print(f'Tickers: {c.fetchone()[0]}'); conn.close()"
```

If it shows `0`, run:
```bash
python cli.py full-load
```

This will load tickers from Wikipedia first, then collect data.

---

### ⚠️ CAUSE 3: Network/Connectivity Issues

**Check internet:**
```bash
python test_yfinance.py
```

This script tests:
- Internet connectivity
- yfinance API access
- Alternative endpoints
- Rate limiting status

**If test shows issues:**
- Check firewall/proxy settings
- Try with VPN (some networks block yfinance)
- Check if ISP blocks financial data APIs

---

### ⚠️ CAUSE 4: Invalid Ticker Symbols

**Check if tickers are valid:**
```bash
cd Scraper
python -c "from Tickers import get_sp500; df = get_sp500(); print(df[['Ticker', 'Security']].head(10))"
```

Look for tickers that don't look right (e.g., contain unusual characters).

**Verify a specific ticker:**
```bash
python -c "import yfinance as yf; print(yf.Ticker('AAPL').history(period='1d'))"
```

If AAPL works, the API is up. If not, yfinance may be down.

---

## Step-by-Step Recovery

### Step 1: Run Diagnostics
```bash
cd Scraper
python diagnose.py
```

This will:
- Check database status
- Look for error patterns
- Suggest fixes based on what it finds

### Step 2: Identify the Issue
Review the diagnostic output. Look for:
- `❌ Rate limit errors detected` → Use solution 1 above
- `⚠️ WARNING: No price data` → Data is missing
- `❌ ERROR: No stocks in database` → Tickers weren't loaded

### Step 3: Apply Fix
Follow the appropriate section above.

### Step 4: Test with One Ticker
Before running full load again:
```bash
cd Scraper
python -c "
import logging
logging.basicConfig(level=logging.DEBUG)
from price_collector import collect_price_data
success, count = collect_price_data('AAPL', full_refresh=True)
print(f'Result: {success}, Records: {count}')
"
```

This tests with just AAPL. If it works, your setup is good.

### Step 5: Run Full Load
Once step 4 succeeds:
```bash
python cli.py full-load
```

Monitor the logs. If you see 429 errors, use the enhanced collector.

---

## Configuration Tweaks

If you're still having issues, try these in `Scraper/config.py`:

```python
# Much longer delays
Config.RATE_LIMIT_DELAY = 5  # 5 seconds between requests

# Smaller batches
Config.BATCH_SIZE = 5  # Process 5 at a time instead of 10

# Skip non-critical data types to speed up
Config.DATA_FREQUENCIES['analyst'].enabled = False
Config.DATA_FREQUENCIES['technicals'].enabled = False

# Just collect prices first
Config.CALCULATE_TECHNICALS = False
Config.FETCH_ANALYST_DATA = False
```

Then retry `python cli.py full-load`.

---

## Alternative: Manual Single-Ticker Test

```bash
cd Scraper
python -c "
import yfinance as yf
import pandas as pd

ticker = 'AAPL'
print(f'Testing {ticker}...')

try:
    stock = yf.Ticker(ticker)
    hist = stock.history(period='1y')
    print(f'✓ Success! Got {len(hist)} days of data')
    print(hist.tail())
except Exception as e:
    print(f'✗ Error: {e}')
"
```

---

## If All Else Fails

Your yfinance IP is likely permanently blocked. Options:

1. **Use a VPN**: Connect to a different IP location
2. **Use alternative API**: Alpha Vantage, Polygon.io, etc.
3. **Wait 24-48 hours**: yfinance blocks typically lift after a day or two
4. **Use different computer/network**: Try from a different location

---

## Recommended Next Steps

1. Run `python diagnose.py` immediately
2. Based on output, choose the appropriate fix
3. If rate limited: Use `price_collector_enhanced.py`
4. If still blocked: Use Alpha Vantage fallback with API key
5. Once data starts flowing: Check `python cli.py status`

---

## Questions?

**Check these files:**
- `Scraper/README_WORKFLOW.md` - Full documentation
- `Scraper/config.py` - All configuration options
- `stock_workflow.log` - Detailed error logs
- `Scraper/test_yfinance.py` - API connectivity test

**Run diagnostics:**
```bash
python diagnose.py
```

This script is specifically designed to identify your issue and suggest fixes.

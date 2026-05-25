# yfinance Error 429 - Complete Fix Guide

## TL;DR - Quick Fix

Your yfinance requests are being rate limited (Error 429). Fix it:

```bash
# Run the quick fix script
python quickfix.py

# Then retry
python Scraper/cli.py full-load
```

If that doesn't work, increase delays:

```python
# Edit Scraper/config.py and change:
Config.RATE_LIMIT_DELAY = 1  # Change to 3-5 seconds
```

---

## What's Error 429?

**HTTP 429 = "Too Many Requests"**

yfinance has rate limits to prevent abuse:
- Free users: ~1-2 requests per second
- Running full load for 1,100+ stocks = ~1,100+ API calls
- If you make them too fast, yfinance blocks your IP

## Why No Data?

1. You tried to load 1,100+ stocks too quickly
2. yfinance returned Error 429 (rate limited)
3. Your program failed and didn't save any data
4. Your IP got blocked temporarily (hours to days)

## Solutions (Best to Worst)

### ✅ Solution 1: Use Enhanced Collector (RECOMMENDED)

I've created `price_collector_enhanced.py` which handles rate limiting automatically.

**To enable it:**

```bash
cd Scraper
mv price_collector.py price_collector_old.py
cp price_collector_enhanced.py price_collector.py
cd ..

# Clear database and try again
rm -r data/stock_data.db
python Scraper/cli.py init-db
python Scraper/cli.py full-load
```

**What the enhanced version does:**
- Automatically detects 429 errors
- Retries with exponential backoff (30s → 60s → 120s)
- Tries alternative yfinance methods
- Falls back to Alpha Vantage (if API key set)
- Keeps trying instead of giving up

---

### ✅ Solution 2: Increase Delays (SIMPLE)

Edit `Scraper/config.py`:

```python
# Find this line:
Config.RATE_LIMIT_DELAY = 1

# Change to:
Config.RATE_LIMIT_DELAY = 3  # 3 seconds between requests
```

**Why this works:**
- Spreads API calls over more time
- Respects yfinance rate limits
- Takes longer (3-4 hours instead of 1) but completes

**Additional tweaks if still failing:**

```python
# Skip non-essential data to speed up
Config.DATA_FREQUENCIES['analyst'].enabled = False
Config.DATA_FREQUENCIES['technicals'].enabled = False

# Smaller batches for better retry handling
Config.BATCH_SIZE = 5

# More retries
Config.MAX_RETRIES = 5
```

Then retry:
```bash
python Scraper/cli.py init-db
python Scraper/cli.py full-load
```

---

### ✅ Solution 3: Use Alternative Data Source (BEST FOR PERMANENT SOLUTION)

Get a free API key from Alpha Vantage:

1. Go to: https://www.alphavantage.co/api
2. Get free API key (no credit card needed)
3. Add to `Scraper/config.py`:

```python
Config.ALPHA_VANTAGE_API_KEY = "YOUR_API_KEY_HERE"
```

4. Enable enhanced collector:
```bash
cd Scraper
mv price_collector.py price_collector_old.py
cp price_collector_enhanced.py price_collector.py
```

5. Run full load:
```bash
python cli.py full-load
```

**Why this is best:**
- Alpha Vantage has better rate limits (5 calls/min free)
- No IP blocking
- Reliable data
- Enhanced collector will use it as fallback

---

### ⚠️ Solution 4: Wait for IP Ban to Lift

If your IP is blocked by yfinance:

```bash
# Option A: Use VPN
# Change your IP with a VPN, then retry

# Option B: Wait
# yfinance bans typically last 24-48 hours

# Option C: Use different network
# Try from phone hotspot or different WiFi
```

---

## Complete Recovery Process

### Step 1: Run Diagnostics

```bash
python quickfix.py
```

This will:
- Test internet connectivity
- Check for rate limiting
- Examine database
- Apply common fixes automatically

### Step 2: Test Single Ticker

```bash
cd Scraper
python -c "
from price_collector import collect_price_data
success, count = collect_price_data('AAPL')
print(f'Result: Success={success}, Records={count}')
"
```

If this works → you can load all data
If this fails → continue troubleshooting

### Step 3: Run Full Load

```bash
python cli.py full-load
```

Monitor the output for:
- ✓ Price collection complete
- ✗ 429 errors (means still rate limited)
- ✗ Failed tickers (try increasing delays)

### Step 4: Check Status

```bash
python cli.py status
```

Should show:
- Stocks: 1,100+
- Price data: millions of records
- Latest data from today

---

## Files Created to Help

### 1. `price_collector_enhanced.py`
- Handles 429 errors automatically
- Retries with backoff
- Fallback to Alpha Vantage
- Drop-in replacement for `price_collector.py`

### 2. `test_yfinance.py`
- Tests yfinance connectivity
- Detects 429 errors
- Shows alternative APIs

### 3. `diagnose.py`
- Analyzes your database
- Shows error patterns
- Recommends fixes

### 4. `quickfix.py`
- Automated diagnostics + fixes
- One-command recovery
- Applies best practices

### 5. `TROUBLESHOOTING.md`
- Complete troubleshooting guide
- Step-by-step recovery
- FAQ and common issues

---

## Configuration Options for Rate Limiting

In `Scraper/config.py`:

```python
# Delay between API calls (seconds)
# Default: 1
# If 429: Increase to 3-5
Config.RATE_LIMIT_DELAY = 3

# Number of tickers per batch
# Default: 10
# If failing: Reduce to 5
Config.BATCH_SIZE = 5

# Max retry attempts
# Default: 3
# If failing: Increase to 5
Config.MAX_RETRIES = 5

# Backoff delay between retries (seconds)
# Default: 5
# If failing: Increase to 10
Config.RETRY_DELAY = 10

# API keys for alternative sources
Config.ALPHA_VANTAGE_API_KEY = "YOUR_KEY"
Config.FMP_API_KEY = "YOUR_KEY"

# Skip non-essential data to speed up
Config.CALCULATE_TECHNICALS = False  # Skip technical indicators
Config.FETCH_ANALYST_DATA = False    # Skip analyst data
```

---

## Performance Impact

| Solution | Speed | Reliability | Cost |
|----------|-------|-------------|------|
| Original (1s delay) | Fast | Poor (429s) | Free |
| Increase delay (3s) | Medium | Good | Free |
| Enhanced collector | Slow | Excellent | Free |
| Alpha Vantage | Medium | Excellent | Free tier |
| Premium API | Fast | Excellent | $ |

**Recommendation:** Use enhanced collector with 3s delays + Alpha Vantage fallback.

---

## Quick Diagnostics

Run this to see your current status:

```bash
cd Scraper
python diagnose.py
```

This shows:
- Database status
- Error patterns
- Specific problems
- Recommended fixes

---

## Common Issues & Fixes

| Issue | Cause | Fix |
|-------|-------|-----|
| No price data | Rate limited | Use enhanced collector |
| 429 errors | Too fast | Increase RATE_LIMIT_DELAY |
| Some tickers fail | Bad ticker symbols | Check Tickers.py output |
| Takes too long | High delays | Use Alpha Vantage fallback |
| IP blocked | Tried too many times | Wait 24h or use VPN |

---

## Still Having Issues?

1. **Run diagnostics:**
   ```bash
   python quickfix.py
   python Scraper/diagnose.py
   ```

2. **Check logs:**
   ```bash
   tail -f Scraper/stock_workflow.log
   ```

3. **Test connectivity:**
   ```bash
   python test_yfinance.py
   ```

4. **Try single ticker:**
   ```bash
   cd Scraper
   python -c "from price_collector import collect_price_data; collect_price_data('AAPL')"
   ```

5. **Read full guide:**
   ```bash
   cat TROUBLESHOOTING.md
   ```

---

## How to Prevent This in Future

1. **Use incremental updates** - After initial load, only refresh stale data:
   ```bash
   python Scraper/cli.py update  # Only new data, much faster
   ```

2. **Configure reasonable delays:**
   ```python
   Config.RATE_LIMIT_DELAY = 2  # Even 2 seconds helps
   ```

3. **Use alternative source:**
   ```python
   Config.ALPHA_VANTAGE_API_KEY = "your_key"  # Backup source
   ```

4. **Split into batches:**
   ```python
   Config.BATCH_SIZE = 5  # Smaller batches
   ```

---

## Summary

| Step | Action | Command |
|------|--------|---------|
| 1 | Auto-fix issues | `python quickfix.py` |
| 2 | Test single ticker | `python Scraper/test_yfinance.py` |
| 3 | Load all data | `python Scraper/cli.py full-load` |
| 4 | Check progress | `python Scraper/cli.py status` |
| 5 | Future updates | `python Scraper/cli.py update` |

Your data loading should now work smoothly with proper rate limit handling!

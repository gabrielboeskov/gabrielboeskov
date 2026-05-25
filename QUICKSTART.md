# Quick Start Guide - Stock Data Workflow

## What You Have

A complete data gathering system for S&P 500 and STOXX 600 stocks with:
- Daily price data (complete history) with **automatic 429 rate limit recovery**
- Company fundamentals (PE, market cap, dividend, etc.)
- Technical indicators (RSI, MACD, Bollinger Bands)
- Analyst ratings and recommendations
- **Smart incremental updates** - only refreshes stale data
- **Built-in error handling** - retries on yfinance blocks with fallback sources

## Setup (One-time)

1. **Initialize the database**:
```bash
cd Scraper
python cli.py init-db
```

2. **Run full load** (30-60 minutes):
```bash
python cli.py full-load
```

This downloads all historical data for 1,100+ stocks.

## Regular Updates (Scheduled)

After initial load, update only stale data (much faster, with error recovery):

```bash
python cli.py update
```

By default:
- Price data updates daily (auto-retries on 429 errors)
- Fundamentals update weekly
- Analyst data updates weekly
- Technical indicators calculated daily

All collectors now include automatic retry logic for rate limiting!

## Check Status

```bash
python cli.py status
```

Shows what data you have and when it was last updated.

## Export Data

```bash
python cli.py export
```

Creates CSV files in `exports/` directory with all data.

## Configuration

Edit `Scraper/config.py` to customize:
- Update frequencies (daily/weekly/custom)
- Rate limiting (default: 3 seconds, optimized for yfinance)
- Which data types to collect
- Alpha Vantage API key for fallback source (already configured!)

**Note:** The system now includes automatic 429 error recovery with:
- Exponential backoff retry strategy
- Alternative yfinance methods
- Alpha Vantage fallback source

## Force Update

Update specific data type immediately:

```bash
python cli.py update --force price
python cli.py update --force fundamentals
python cli.py update --force analyst
```

## Access Data in Python

```python
import pandas as pd
from Scraper.database import get_connection

conn = get_connection()

# Get latest AAPL price
df = pd.read_sql_query("""
    SELECT date, close FROM stock_prices 
    WHERE ticker = 'AAPL' 
    ORDER BY date DESC LIMIT 1
""", conn)

print(df)
conn.close()
```

## Logs

All operations logged to `Scraper/stock_workflow.log`.

Enable verbose logging:
```bash
python cli.py -v update
```

## How It Works

### Initial Load
- Gets all tickers from S&P 500 & STOXX 600
- Downloads complete price history from yfinance
- Fetches fundamentals and analyst data
- Calculates technical indicators
- Stores everything in SQLite database

### Incremental Updates
- Checks last update timestamp for each data type
- Only downloads data that's older than configured frequency
- Uses metadata to skip current data
- Smart failure handling - one failed ticker doesn't block others

### Database Structure
- `stocks` - Master ticker list
- `stock_prices` - Daily OHLCV data
- `stock_fundamentals` - Company metrics
- `stock_technicals` - Calculated indicators
- `stock_analyst_data` - Analyst ratings
- `stock_metadata` - Update timestamps & status

## Key Features

✓ **Incremental updates** - Never re-download current data
✓ **Configurable frequencies** - Different update schedules per data type
✓ **Error resilience** - Failed ticker doesn't block workflow
✓ **Smart rate limiting** - Respects API limits
✓ **Comprehensive logging** - Know exactly what happened
✓ **Easy queries** - Standard SQL access to all data
✓ **Data export** - CSV files for analysis

## Typical Workflow

**Day 1**: Initialize & full load
```bash
python cli.py init-db
python cli.py full-load  # Let it run 30-60 minutes
```

**Day 2+**: Daily updates
```bash
python cli.py update  # Only takes 5-10 minutes
python cli.py status  # Check what's current
```

**Weekly**: Export for analysis
```bash
python cli.py export
```

## Troubleshooting

**Database locked?**
- Close any other connections, retry

**No data for ticker?**
- Check logs for API errors
- Ticker may be delisted or invalid

**Slow performance?**
- Reduce rate limit delay in config.py
- Check network connectivity
- Consider time-of-day (avoid peak hours)

## See Also

- `Scraper/README_WORKFLOW.md` - Detailed documentation
- `Scraper/config.py` - All configuration options
- `Scraper/stock_workflow.log` - Full operation logs

## Next Steps

1. Run the initial load
2. Monitor the logs
3. Check status after load completes
4. Customize config.py if needed
5. Schedule regular `python cli.py update` runs

Enjoy your stock data!

# Stock Data & Financial Advice Workflow

Complete data gathering and incremental update system for S&P 500 and STOXX 600 stocks with financial metrics, technical indicators, and analyst data.

## Overview

This workflow provides:

1. **Initial Full Load**: One-time download of all historical data for 1,100+ stocks
   - Daily OHLCV price data (full history) with **automatic 429 error recovery**
   - Company fundamentals (PE ratio, market cap, dividend, EPS, etc.)
   - Technical indicators (RSI, MACD, Bollinger Bands, moving averages)
   - Analyst ratings and recommendations

2. **Smart Incremental Updates**: Only refresh data that's stale
   - Configurable update frequencies per data type
   - Timestamp-based tracking to avoid redundant downloads
   - **Automatic retry on yfinance rate limits (429 errors)**
   - **Fallback to Alpha Vantage if yfinance blocked**
   - Automatic exponential backoff strategy
   - Detailed logging of all operations

## Architecture

### Database (SQLite)

- **stocks**: Master ticker list with metadata
- **stock_prices**: Daily OHLCV data with indices for fast queries
- **stock_fundamentals**: Company metrics (PE, market cap, dividend, etc.)
- **stock_technicals**: Calculated indicators from price data
- **stock_analyst_data**: Analyst ratings and recommendations
- **stock_metadata**: Tracks last update timestamp per ticker per data type

### Data Collection Modules

- **price_collector.py**: Downloads daily prices from yfinance (enhanced with 429 error handling)
- **fundamentals_collector.py**: Gathers company metrics
- **technicals_collector.py**: Calculates technical indicators
- **analyst_collector.py**: Fetches analyst data
- **config.py**: Centralized configuration (includes Alpha Vantage API key support)

### Workflows

- **initial_load.py**: Full load orchestration
- **incremental_update.py**: Smart update scheduler
- **cli.py**: User-friendly command-line interface

## Installation

1. Ensure requirements are installed:

```bash
pip install -r requirements.txt
```

2. Place this in your Scraper directory alongside `Tickers.py` and `Data_gathering.py`

## Usage

### Initialize Database

First time setup only:

```bash
python cli.py init-db
```

### Full Load (One-time)

Download all historical data for all stocks (~30-60 minutes depending on API rate limits):

```bash
python cli.py full-load
```

This will:
1. Load all S&P 500 and STOXX 600 tickers into the database
2. Download complete price history for all stocks
3. Collect fundamental data for all companies
4. Fetch analyst ratings
5. Calculate technical indicators

### Incremental Update (Scheduled)

Update only stale data based on configured frequencies:

```bash
python cli.py update
```

By default:
- Price data: Updated daily
- Fundamentals: Updated weekly
- Analyst data: Updated weekly
- Technicals: Calculated daily from price data

### Force Update Specific Data Type

Update a specific data type regardless of timestamp:

```bash
python cli.py update --force price
python cli.py update --force fundamentals
python cli.py update --force analyst
```

### Check Database Status

```bash
python cli.py status
```

Shows:
- Total stocks in database
- Number of price records and which tickers have data
- Count of fundamentals, analyst data, and technicals
- Last update timestamps for each data type

### View Configuration

```bash
python cli.py config
```

Shows current update frequencies and feature settings.

### Export Data to CSV

```bash
python cli.py export
```

Exports to `exports/` directory:
- `stocks.csv`: Master ticker list
- `latest_prices.csv`: Most recent price for each stock
- `fundamentals.csv`: Company metrics
- `analyst_data.csv`: Analyst ratings

## Configuration

Edit `Scraper/config.py` to customize:

### Update Frequencies

```python
DATA_FREQUENCIES = {
    'price': DataTypeConfig('price', 24),       # Daily
    'fundamentals': DataTypeConfig('fundamentals', 168),  # Weekly
    'technicals': DataTypeConfig('technicals', 24),       # Daily
    'analyst': DataTypeConfig('analyst', 168),  # Weekly
}
```

### Rate Limiting

```python
# Already optimized for yfinance (3 seconds)
RATE_LIMIT_DELAY = 3  # seconds between API calls

# Automatic 429 error recovery
ENABLE_RATE_LIMIT_RECOVERY = True  # Auto-retry on rate limits

# Exponential backoff strategy
MAX_RETRIES = 3
RETRY_DELAY = 5

# Fallback API source (already configured!)
ALPHA_VANTAGE_API_KEY = "2OA1TYSA5QIJGS3A"
```

The system will:
1. Try yfinance first
2. If rate limited (429), retry with exponential backoff
3. Try alternative yfinance methods (yf.download)
4. Fall back to Alpha Vantage as last resort

### Features

```python
CALCULATE_TECHNICALS = True    # Calculate indicators
FETCH_ANALYST_DATA = True      # Fetch analyst ratings
VALIDATE_DATA_QUALITY = True   # Validate incoming data
```

## Data Flow

### Initial Load

```
Tickers.py (get_sp500, get_stoxx600)
    ↓
database.insert_stock()
    ↓
price_collector.collect_prices_batch()
fundamentals_collector.collect_fundamentals_batch()
analyst_collector.collect_analyst_batch()
    ↓
technicals_collector.collect_technicals_batch()
    ↓
SQLite Database
```

### Incremental Update

```
incremental_update.run_scheduled_update()
    ↓
get_tickers_needing_update() → Check last_updated timestamps
    ↓
collect_*_batch() → Only for stale tickers
    ↓
database.update_metadata() → Mark as current
    ↓
SQLite Database
```

## Querying Data

### Connect to Database

```python
from database import get_connection
import pandas as pd

conn = get_connection()

# Get latest price for AAPL
df = pd.read_sql_query("""
    SELECT date, close FROM stock_prices 
    WHERE ticker = 'AAPL' 
    ORDER BY date DESC LIMIT 1
""", conn)

conn.close()
```

### Common Queries

```sql
-- All stocks with P/E < 15
SELECT s.ticker, s.name, f.pe_ratio, f.dividend_yield
FROM stocks s
JOIN stock_fundamentals f ON s.ticker = f.ticker
WHERE f.pe_ratio < 15
ORDER BY f.pe_ratio ASC;

-- Latest technical indicators for a stock
SELECT ticker, date, rsi, macd, bb_upper, bb_lower
FROM stock_technicals
WHERE ticker = 'AAPL'
ORDER BY date DESC
LIMIT 20;

-- Analyst data - stocks with highest target prices
SELECT s.ticker, s.name, a.target_price, a.recommendation_rating, a.number_of_analysts
FROM stocks s
JOIN stock_analyst_data a ON s.ticker = a.ticker
WHERE a.target_price IS NOT NULL
ORDER BY a.target_price DESC
LIMIT 10;
```

## Logging

All operations are logged to:
- **Console**: Real-time progress
- **stock_workflow.log**: Complete log file for debugging

Enable verbose logging:

```bash
python cli.py -v update
```

## Error Handling

- **Failed ticker**: Doesn't block others, logged for review
- **API rate limit**: Automatic retry with backoff
- **Missing data**: Logged as warning, skips metadata update
- **Database errors**: Rolled back, error message stored in metadata

Check failed tickers in logs or via database:

```python
from database import get_connection

conn = get_connection()
cursor = conn.cursor()
cursor.execute("""
    SELECT ticker, data_type, error_message, last_updated
    FROM stock_metadata
    WHERE status = 'error'
""")
print(cursor.fetchall())
conn.close()
```

## Performance Notes

- **Full load**: 30-60 minutes (depends on API rate limits and network)
- **Incremental update**: 5-10 minutes (only updates stale data)
- **Technical calculation**: 5-15 minutes (CPU-bound, parallelizable)
- **Rate limiting**: 1 second between API calls (configurable)

### Optimization Tips

1. **Adjust batch size** if you have stable connectivity:
   ```python
   Config.BATCH_SIZE = 20  # More tickers per checkpoint
   ```

2. **Reduce rate limit delay** for faster collection:
   ```python
   Config.RATE_LIMIT_DELAY = 0.5  # 500ms between calls
   ```

3. **Skip non-essential data types**:
   ```python
   Config.DATA_FREQUENCIES['analyst'].enabled = False
   ```

## Extending the System

### Add a New Data Type

1. Create collector: `new_collector.py`
2. Add to config: `DATA_FREQUENCIES['new_type'] = ...`
3. Add table to database schema in `database.py`
4. Add collection step to `initial_load.py`
5. Add update step to `incremental_update.py`

### Use Alternative Data Sources

Update collectors to use different APIs:

```python
# In price_collector.py
def get_stock_price_data(ticker):
    # Replace yfinance with your API
    return fetch_from_alternative_source(ticker)
```

## Troubleshooting

### Database locked error

Close any other connections to the database and retry.

### No data found for ticker

The ticker may be:
- Delisted or no longer traded
- Ticker format incorrect (check Tickers.py output)
- Invalid on yfinance

Check logs for specific error messages.

### Slow update performance

1. Check network connection
2. Reduce batch size to handle timeouts
3. Increase rate limit delay if hitting API limits
4. Consider running during off-peak hours

### Mixed S&P 500 / STOXX 600 data

Metadata includes `index_name` and `region` to distinguish:

```sql
SELECT ticker, name, index_name, region
FROM stocks
WHERE region = 'Europe';
```

## License

Same as parent project.

## Support

Check `stock_workflow.log` for detailed error information.

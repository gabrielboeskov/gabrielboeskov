# Stock Data Workflow - File Index

## 📚 Documentation

- **README_WORKFLOW.md** - Complete system documentation
  - Architecture overview
  - Installation & setup
  - Detailed usage guide
  - Configuration options
  - SQL query examples
  - Troubleshooting

- **QUICKSTART.md** (parent directory) - Quick reference
  - Fast setup steps
  - Common commands
  - Basic workflow

## 🗄️ Database & Configuration

- **database.py** - SQLite database management
  - Schema initialization
  - CRUD operations
  - Metadata tracking
  - Helper functions
  - Usage: `from database import init_database, get_connection`

- **config.py** - Central configuration
  - Update frequencies per data type
  - Rate limiting settings
  - Feature flags
  - API key placeholders
  - Edit this to customize behavior

## 📊 Data Collection Modules

Each module handles one type of data:

- **price_collector.py** - Daily OHLCV price data
  - Full history downloads
  - Incremental updates
  - Functions: `collect_price_data()`, `collect_prices_batch()`

- **fundamentals_collector.py** - Company metrics
  - PE ratio, market cap, dividend yield
  - EPS, revenue, profit margin
  - Functions: `collect_fundamentals()`, `collect_fundamentals_batch()`

- **technicals_collector.py** - Calculated indicators
  - RSI, MACD, Bollinger Bands, Moving Averages
  - Functions: `collect_technicals()`, `collect_technicals_batch()`

- **analyst_collector.py** - Analyst data
  - Consensus ratings, target prices
  - Functions: `collect_analyst_data()`, `collect_analyst_batch()`

## 🚀 Workflows

- **initial_load.py** - Full load orchestration
  - One-time setup for all data
  - Loads tickers from Tickers.py
  - Downloads complete history
  - Entry point: `run_full_load_workflow()`

- **incremental_update.py** - Smart incremental updates
  - Runs on schedule (daily/weekly based on config)
  - Only fetches stale data
  - Manual force-update capability
  - Entry points: `run_scheduled_update()`, `force_update()`

- **cli.py** - Command-line interface
  - User-friendly commands
  - Database management
  - Status checking
  - Data export
  - Entry point: `python cli.py <command>`

## 🔧 CLI Commands

```bash
# Initialize (one-time)
python cli.py init-db

# Full load (one-time, 30-60 minutes)
python cli.py full-load

# Update (regular, 5-10 minutes)
python cli.py update

# Force specific update
python cli.py update --force price

# Check status
python cli.py status

# View config
python cli.py config

# Export to CSV
python cli.py export

# Verbose logging
python cli.py -v update
```

## 🎓 Example Queries

- **example_queries.py** - 12 example SQL queries
  - Latest prices
  - P/E ratio analysis
  - Dividend stocks
  - Technical signals
  - Analyst ratings
  - And more...
  
  Run with: `python example_queries.py`

## 📈 Data Stored

### Database Tables

- **stocks** - Master ticker list
  - ticker, name, index_name (S&P 500 or STOXX 600)
  - region (USA or Europe), sector

- **stock_prices** - Daily OHLCV data
  - ticker, date, open, high, low, close, volume, adj_close

- **stock_fundamentals** - Company metrics
  - ticker, pe_ratio, market_cap, dividend_yield, eps
  - revenue, profit_margin, debt_to_equity, roe, etc.

- **stock_technicals** - Calculated indicators
  - ticker, date, rsi, macd, bollinger bands, moving averages

- **stock_analyst_data** - Analyst information
  - ticker, recommendation_rating, target_price, number_of_analysts

- **stock_metadata** - Update tracking
  - ticker, data_type, last_updated, status, error_message

Database location: `../data/stock_data.db`

## 🔄 Data Flow Diagram

```
INITIAL LOAD:
Tickers.py → initial_load.py → [collectors] → database.py → stock_data.db

INCREMENTAL UPDATES:
incremental_update.py → [collectors] → database.py → stock_data.db

QUERIES:
cli.py / example_queries.py ← database.py ← stock_data.db
```

## 🎯 Typical Workflow

1. **First time setup** (Day 1):
   ```bash
   python cli.py init-db
   python cli.py full-load    # 30-60 minutes
   ```

2. **Regular updates** (Daily/Weekly):
   ```bash
   python cli.py update       # 5-10 minutes
   ```

3. **Check progress**:
   ```bash
   python cli.py status
   ```

4. **Export & analyze**:
   ```bash
   python cli.py export
   # Or use example_queries.py
   ```

## ⚙️ Configuration Guide

Edit **config.py** to customize:

```python
# Change update frequencies (hours)
DATA_FREQUENCIES['price'] = 24      # Daily
DATA_FREQUENCIES['fundamentals'] = 168  # Weekly

# Adjust rate limiting (seconds)
RATE_LIMIT_DELAY = 0.5  # Faster downloads

# Toggle features
CALCULATE_TECHNICALS = True
FETCH_ANALYST_DATA = True
```

See README_WORKFLOW.md for full configuration options.

## 📦 File Sizes

- database.py: 13.8 KB
- price_collector.py: 6.6 KB
- fundamentals_collector.py: 5.7 KB
- technicals_collector.py: 7.8 KB
- analyst_collector.py: 5.4 KB
- initial_load.py: 7.3 KB
- incremental_update.py: 7.6 KB
- cli.py: 9.4 KB
- config.py: 2.6 KB
- example_queries.py: 7.2 KB
- README_WORKFLOW.md: 9.1 KB

**Total: ~82 KB**

## 🔗 Integration with Existing Code

- Uses `Tickers.py` (get_sp500, get_stoxx600)
- Compatible with `Data_gathering.py` structure
- Respects existing `requirements.txt` dependencies
- Stores data in `data/` directory

## 🚀 Getting Started

1. Read **QUICKSTART.md** (parent directory)
2. Run `python cli.py init-db`
3. Run `python cli.py full-load`
4. Check `python cli.py status`
5. Explore data with `example_queries.py`
6. Customize in `config.py` as needed

## 📖 Further Reading

- README_WORKFLOW.md - Comprehensive documentation
- example_queries.py - Learn SQL queries on this data
- config.py - Understand all configuration options
- stock_workflow.log - Debug information

## 💡 Tips

- Start with small test first: Edit config.py to get just 1 ticker
- Check logs for any issues: tail -f stock_workflow.log
- Use verbose mode for debugging: python cli.py -v update
- Export data for use in other tools: python cli.py export

## ❓ Questions?

Check the comprehensive documentation:
1. QUICKSTART.md - Quick reference
2. README_WORKFLOW.md - Complete guide
3. stock_workflow.log - Debug info
4. example_queries.py - Data access patterns

Good luck with your stock data analysis!

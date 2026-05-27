# Stock Analysis Playground - Setup Guide

## Overview

This is an offline stock data analysis platform designed for quantitative research and experimentation. It provides:

- **Data Pipeline**: Automated data gathering from yfinance with SQLite storage
- **Data Loader**: Access to locally-stored stock data for analysis
- **Analysis Playground**: Tools for technical indicators, machine learning, and semantic analysis
- **Report Generator**: Create professional HTML/Markdown reports

## Setup

### 1. Install Dependencies

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2. Verify Data

Check that your stock data database exists:

```bash
ls -la data/stock_data.db  # macOS/Linux
dir data\stock_data.db     # Windows
```

If it doesn't exist, populate it using the Scraper:

```bash
cd Scraper
python initial_load.py      # First-time load of all tickers
python incremental_update.py # Update existing data
```

## Project Structure

```
.
├── data/
│   └── stock_data.db          # SQLite database with all stock data
├── reports/                   # Generated analysis reports (HTML/MD)
├── Scraper/                   # Data gathering pipeline
│   ├── Data_gathering.py      # Main orchestrator
│   ├── database.py            # DB schema & operations
│   └── collectors/            # Individual data collectors
├── loader.py                  # Load data into pandas DataFrames
├── indicators.py              # Technical indicators library
├── report_generator.py        # HTML/Markdown report generation
└── example_*.py              # Example analysis scripts
```

## Quick Start

### Example 1: Basic Technical Analysis

```bash
python example_technical_analysis.py
```

This performs simple analysis on AAPL:
- Moving average trends
- RSI signals
- Bollinger Bands
- ADX trend strength

### Example 2: Machine Learning Analysis

```bash
python example_ml_analysis.py
```

Trains ML models to predict price movements:
- Linear Regression
- Random Forest
- Feature importance analysis

### Example 3: Custom Analysis (Python)

```python
from loader import StockDataLoader
from indicators import add_all_indicators
import pandas as pd

# Load data
loader = StockDataLoader()
prices = loader.get_price_history("MSFT", start_date="2024-01-01")

# Add indicators
prices = add_all_indicators(prices)

# Analyze
print(prices[['close', 'SMA_20', 'RSI_14']].tail(10))
```

### Example 4: Interactive Analysis (Jupyter)

```bash
jupyter lab
```

Create a new notebook and explore data interactively:

```python
%matplotlib inline
from loader import StockDataLoader
import matplotlib.pyplot as plt

loader = StockDataLoader()
prices = loader.get_price_history("TSLA")
prices['close'].plot(figsize=(12, 6))
plt.show()
```

## API Reference

### StockDataLoader

```python
loader = StockDataLoader(db_path="data/stock_data.db")

# Load price history
prices = loader.get_price_history("AAPL", start_date="2023-01-01")

# Get latest fundamentals
fundamentals = loader.get_fundamentals("AAPL")

# Get technicals
technicals = loader.get_technicals("AAPL", limit=500)

# Get analyst ratings
analysts = loader.get_analyst_ratings("AAPL")

# Create comprehensive dataset
dataset = loader.create_analysis_dataset("AAPL", lookback_days=1000)

# List available tickers
tickers = loader.get_all_tickers()
```

### Indicators

```python
from indicators import *

# Individual indicators
sma_20 = sma(prices['close'], period=20)
rsi_14 = rsi(prices['close'], period=14)
macd, signal, histogram = macd(prices['close'])

# Bollinger Bands
upper, middle, lower = bollinger_bands(prices['close'])

# Trend indicators
adx, plus_di, minus_di = adx(prices['high'], prices['low'], prices['close'])

# Add all at once
prices = add_all_indicators(prices)
```

### Report Generation

```python
from report_generator import ReportGenerator

generator = ReportGenerator(output_dir="reports")

sections = {
    "Summary": "<p>Analysis summary</p>",
    "Results": "<p>Key findings</p>"
}

# Generate HTML
generator.create_html_report(
    title="Analysis Report",
    sections=sections,
    ticker="AAPL",
    filename="my_analysis"
)

# Generate Markdown
generator.create_markdown_report(
    title="Analysis Report",
    sections=sections,
    ticker="AAPL"
)
```

## Common Analysis Workflows

### 1. Momentum Screening

Find stocks with strong momentum:

```python
from loader import StockDataLoader
from indicators import rsi, sma

loader = StockDataLoader()
tickers = loader.get_all_tickers()

momentum_stocks = []
for ticker in tickers:
    prices = loader.get_price_history(ticker)
    if prices.empty:
        continue
    
    prices['RSI'] = rsi(prices['close'])
    
    if prices['RSI'].iloc[-1] > 70:  # Overbought
        momentum_stocks.append(ticker)

print(f"High momentum stocks: {momentum_stocks}")
```

### 2. Trend Following

Identify stocks in strong trends:

```python
from indicators import sma, adx

prices = loader.get_price_history(ticker)
prices['SMA20'] = sma(prices['close'], 20)
prices['SMA50'] = sma(prices['close'], 50)
prices['ADX'], _, _ = adx(prices['high'], prices['low'], prices['close'])

# Strong uptrend
is_uptrend = (prices['SMA20'].iloc[-1] > prices['SMA50'].iloc[-1]) and (prices['ADX'].iloc[-1] > 25)
```

### 3. Mean Reversion

Find overbought/oversold opportunities:

```python
prices = loader.get_price_history(ticker)
prices['BB_U'], prices['BB_M'], prices['BB_L'] = bollinger_bands(prices['close'])

# Price at lower band - potential bounce
is_oversold = prices['close'].iloc[-1] < prices['BB_L'].iloc[-1]

# Price at upper band - potential pullback
is_overbought = prices['close'].iloc[-1] > prices['BB_U'].iloc[-1]
```

### 4. Machine Learning Prediction

Predict next 5 days of returns:

```python
from example_ml_analysis import train_ml_models

train_ml_models("AAPL", lookforward=5)
```

## Data Update

To keep data fresh, run periodic updates:

```bash
cd Scraper
python incremental_update.py
```

This updates all existing tickers with new price data while preserving historical records.

## Advanced Usage

### Custom Features

Build your own analysis by extending indicators:

```python
def custom_indicator(prices, param1, param2):
    """Your custom indicator logic."""
    result = prices['close'] * param1 + prices['volume'] * param2
    return result
```

### Backtesting

Test trading strategies on historical data:

```python
# Create signals
prices['Signal'] = 0
prices.loc[prices['SMA_20'] > prices['SMA_50'], 'Signal'] = 1

# Calculate returns
prices['Returns'] = prices['close'].pct_change()
prices['Strategy_Returns'] = prices['Signal'].shift(1) * prices['Returns']

# Performance metrics
total_return = (1 + prices['Strategy_Returns']).prod() - 1
sharpe_ratio = prices['Strategy_Returns'].mean() / prices['Strategy_Returns'].std() * np.sqrt(252)

print(f"Total Return: {total_return*100:.2f}%")
print(f"Sharpe Ratio: {sharpe_ratio:.2f}")
```

## Troubleshooting

**Q: "Database not found" error**
- A: Initialize data first with `Scraper/initial_load.py`

**Q: Indicators return NaN values**
- A: This is normal for the first N periods (e.g., RSI with period=14 has 13 NaN values). Use `.dropna()` when needed.

**Q: Import errors for ML libraries**
- A: Ensure all dependencies are installed: `pip install -r requirements.txt`

**Q: Jupyter not found**
- A: Install: `pip install jupyter jupyter-lab`

## Resources

- [Pandas Documentation](https://pandas.pydata.org/docs/)
- [Scikit-learn Guide](https://scikit-learn.org/stable/)
- [Technical Analysis Explained](https://www.investopedia.com/terms/t/technicalanalysis.asp)
- [Machine Learning for Trading](https://www.coursera.org/learn/trading-algo)

## Next Steps

1. Explore the example scripts
2. Create your first analysis notebook
3. Build custom indicators
4. Test trading strategies
5. Generate professional reports

Happy analyzing!

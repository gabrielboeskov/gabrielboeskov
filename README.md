# Stock Analysis Playground

An offline quantitative analysis platform for stock research, combining data gathering, technical analysis, machine learning, and professional reporting.

## Features

✨ **Data Pipeline**: Automated collection and storage of stock data, fundamentals, technicals, and analyst opinions

📊 **Technical Analysis**: 20+ technical indicators (SMA, RSI, MACD, Bollinger Bands, ADX, etc.)

🤖 **Machine Learning**: Ready-to-use ML models for price prediction and pattern recognition

📈 **Advanced Analysis**: Custom indicators, backtesting, multi-asset screening

📝 **Report Generation**: Professional HTML and Markdown analysis reports

🧪 **Jupyter Integration**: Interactive notebooks for exploration and experimentation

## Quick Start

```bash
# Setup
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# Run examples
python example_technical_analysis.py
python example_ml_analysis.py

# Interactive analysis
jupyter lab
```

## Project Structure

```
.
├── data/stock_data.db          # Local SQLite database
├── reports/                     # Generated analysis reports
├── Scraper/                     # Data gathering pipeline
├── loader.py                    # Data loading interface
├── indicators.py                # Technical indicators library
├── report_generator.py          # Report generation
├── example_technical_analysis.py   # Basic TA example
├── example_ml_analysis.py       # ML prediction example
├── SETUP.md                     # Installation & setup guide
└── ANALYSIS_GUIDE.md           # Detailed analysis workflows
```

## Usage

### Load Data

```python
from loader import StockDataLoader
from indicators import add_all_indicators

loader = StockDataLoader()
prices = loader.get_price_history("AAPL", start_date="2024-01-01")
prices = add_all_indicators(prices)
```

### Quick Analysis

```python
python example_technical_analysis.py  # Technical indicators
python example_ml_analysis.py         # ML predictions
```

### Create Reports

```python
from report_generator import ReportGenerator

generator = ReportGenerator()
generator.create_html_report("My Analysis", sections={"Key Findings": "<p>...</p>"}, ticker="AAPL")
```

### Jupyter Exploration

```bash
jupyter lab
# Create new notebook and explore data interactively
```

## Key APIs

**StockDataLoader**
- `get_price_history(ticker, start_date, end_date)`
- `get_fundamentals(ticker)`
- `get_technicals(ticker)`
- `get_analyst_ratings(ticker)`
- `get_all_tickers()`

**Indicators**
- `sma()`, `ema()` - Moving averages
- `rsi()` - Relative Strength Index
- `macd()` - MACD indicator
- `bollinger_bands()` - Bollinger Bands
- `atr()`, `adx()` - Volatility & trend
- `add_all_indicators()` - Add all at once

**ReportGenerator**
- `create_html_report()` - Generate HTML reports
- `create_markdown_report()` - Generate Markdown reports

## Examples

### Technical Screening

Find bullish stocks:

```python
from indicators import sma, rsi

for ticker in loader.get_all_tickers():
    prices = loader.get_price_history(ticker)
    if prices['close'].iloc[-1] > sma(prices['close'], 50).iloc[-1]:
        if rsi(prices['close']).iloc[-1] > 50:
            print(f"🟢 {ticker} - Bullish")
```

### ML Prediction

```python
from example_ml_analysis import train_ml_models
train_ml_models("TSLA", lookforward=5)  # Predict 5-day return
```

### Backtesting

```python
prices['Position'] = (prices['close'] > sma(prices['close'], 20)).astype(int)
prices['Returns'] = prices['close'].pct_change()
prices['Strategy_Returns'] = prices['Position'].shift(1) * prices['Returns']
total_return = (1 + prices['Strategy_Returns']).prod() - 1
```

## Data Management

### Update Data

```bash
cd Scraper
python incremental_update.py  # Update all tickers
```

### Initialize Data

```bash
cd Scraper
python initial_load.py  # First-time setup
```

## Documentation

- **[SETUP.md](SETUP.md)** - Installation, setup, and quick start
- **[ANALYSIS_GUIDE.md](ANALYSIS_GUIDE.md)** - Detailed workflows and advanced techniques

## Technology Stack

- **Data**: yfinance, pandas, numpy
- **ML**: scikit-learn, xgboost
- **Notebooks**: Jupyter, JupyterLab
- **Visualization**: matplotlib, seaborn
- **NLP**: NLTK, spaCy (for FED reports)
- **Database**: SQLite

## Workflows

### 30-Min Screening
Find stocks with bullish technical setup - Quick scan across all tickers

### 2-3 Hour Deep Dive
Comprehensive single-stock analysis with technicals + ML + reporting

### 4+ Hour Strategy Backtest
Test trading strategy on historical data with performance metrics

## Next Steps

1. Read [SETUP.md](SETUP.md) for installation
2. Run example scripts to get familiar
3. Explore data with Jupyter
4. Create your first custom analysis
5. Generate professional reports

## License

Personal project for research purposes.

---

**Happy analyzing! 📊**

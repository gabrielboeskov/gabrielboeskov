# Stock Dashboard - Setup & Usage Guide

## Overview

Complete web-based dashboard for stock data exploration, technical analysis, and strategy backtesting. Built with React frontend and FastAPI backend, leveraging your existing S&P 500 and STOXX 600 stock data.

## Architecture

### Backend (FastAPI)
- **Framework**: FastAPI with uvicorn
- **Database**: SQLite (connects to your existing `data/stock_data.db`)
- **Services**:
  - `data_service.py` - Data retrieval and queries
  - `analysis_service.py` - Technical indicator calculations
  - `backtest_service.py` - Trading strategy backtesting

### Frontend (React + Vite)
- **UI Library**: React 18 with Tailwind CSS
- **Charts**: Recharts for interactive visualizations
- **Pages**:
  - Overview - Dashboard home
  - Data Explorer - Stock selection and visualization
  - Analysis - Technical indicator calculations
  - Backtesting - Strategy testing and optimization

## Installation

### 1. Backend Setup

```bash
cd dashboard/backend

# Create virtual environment
python -m venv venv
source venv/Scripts/activate  # On Windows

# Install dependencies
pip install -r requirements.txt
```

### 2. Frontend Setup

```bash
cd dashboard/frontend

# Install dependencies
npm install
```

## Running the Application

### Start Backend (Terminal 1)

```bash
cd dashboard/backend
source venv/Scripts/activate  # On Windows

python -m uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

Backend will be available at: `http://localhost:8000`
API documentation (Swagger): `http://localhost:8000/docs`

### Start Frontend (Terminal 2)

```bash
cd dashboard/frontend

npm run dev
```

Frontend will be available at: `http://localhost:3000`

## Features

### 📊 Data Explorer
- Search and filter stocks by:
  - Index (S&P 500, STOXX 600)
  - Sector
  - Ticker or company name
- View detailed stock information:
  - Current price and change
  - Market cap, P/E ratio, dividend yield
  - 52-week highs and lows
  - EPS and ROE
- Interactive price charts with technical overlays
- Date range selection

### 📈 Technical Analysis
Available technical indicators:
- **RSI** (Relative Strength Index)
- **MACD** (Moving Average Convergence Divergence)
- **Bollinger Bands**
- **Moving Averages** (SMA, EMA)
- **ATR** (Average True Range)
- **Stochastic Oscillator**

Calculate indicators for any stock with custom date ranges.

### 🧪 Backtesting
Test trading strategies with:
- **Built-in Strategies**:
  - SMA Crossover
  - RSI Oversold/Overbought
  - Bollinger Bands Breakout
  - MACD Crossover

- **Customizable Parameters**:
  - Strategy-specific parameters
  - Initial capital
  - Position size
  - Commission rates

- **Comprehensive Metrics**:
  - Total return, annual return
  - Sharpe ratio, max drawdown
  - Win rate, profit factor
  - Trade statistics

- **Visualizations**:
  - Equity curve
  - Trade-by-trade history
  - Performance metrics dashboard

## API Endpoints

### Data Endpoints
- `GET /api/stocks` - List all stocks with filtering
- `GET /api/stocks/{ticker}/overview` - Stock overview
- `GET /api/stocks/{ticker}/prices` - Price history
- `GET /api/stocks/{ticker}/technicals` - Technical indicators
- `GET /api/stocks/compare` - Compare multiple stocks

### Analysis Endpoints
- `POST /api/analysis/calculate-indicators` - Calculate custom indicators
- `POST /api/analysis/correlation` - Correlation matrix
- `POST /api/analysis/moving-averages` - Custom moving averages

### Backtesting Endpoints
- `POST /api/backtest/run` - Run backtest
- `POST /api/backtest/optimize` - Optimize parameters
- `POST /api/backtest/compare-strategies` - Compare strategies

### Utility Endpoints
- `GET /api/health` - Health check
- `GET /api/sectors` - Available sectors
- `GET /api/indices` - Available indices

## Project Structure

```
dashboard/
├── backend/
│   ├── requirements.txt
│   ├── main.py                    # FastAPI app
│   ├── schemas.py                 # Pydantic models
│   └── services/
│       ├── data_service.py        # Data access
│       ├── analysis_service.py    # Technical analysis
│       └── backtest_service.py    # Backtesting engine
└── frontend/
    ├── package.json
    ├── index.html
    ├── vite.config.js
    ├── tailwind.config.js
    └── src/
        ├── main.jsx
        ├── App.jsx
        ├── index.css
        ├── pages/
        │   ├── OverviewPage.jsx
        │   ├── DataExplorer.jsx
        │   ├── AnalysisPage.jsx
        │   └── BacktestPage.jsx
        └── components/
            ├── DashboardLayout.jsx
            ├── StockSelector.jsx
            ├── PriceChart.jsx
            ├── StockMetrics.jsx
            └── BacktestResults.jsx
```

## Usage Examples

### Example 1: Explore Stock Data
1. Go to **Data Explorer**
2. Search for "AAPL"
3. Click "Add" to add it to your selection
4. View the stock's metrics and price chart
5. Toggle technical indicators (SMA 20, SMA 50, etc.)

### Example 2: Analyze Technical Indicators
1. Go to **Analysis**
2. Enter ticker "MSFT"
3. Select indicators: RSI, MACD, Bollinger Bands
4. Click "Calculate Indicators"
5. Review the indicator values in the results table

### Example 3: Run a Backtest
1. Go to **Backtesting**
2. Enter ticker "GOOGL"
3. Select strategy "SMA Crossover"
4. Configure parameters:
   - Fast Period: 20
   - Slow Period: 50
5. Set dates and capital
6. Click "Run Backtest"
7. Review results including equity curve and trades

## Extending the Dashboard

### Adding New Indicators

Edit `dashboard/backend/services/analysis_service.py`:

```python
@staticmethod
def _calculate_my_indicator(prices: pd.Series) -> pd.Series:
    # Your indicator logic
    return result
```

Then add it to the `calculate_indicators` method:
```python
elif indicator.lower() == "my_indicator":
    df["MY_INDICATOR"] = self._calculate_my_indicator(df["close"])
```

### Adding New Strategies

Edit `dashboard/backend/services/backtest_service.py` in the `_generate_signals` method:

```python
elif strategy_name == "my_strategy":
    # Your signal generation logic
    df.loc[condition, "signal"] = 1  # Buy
    df.loc[condition, "signal"] = -1  # Sell
```

### Customizing UI

All frontend components use Tailwind CSS. Edit classes in `.jsx` files to customize styling.

## Performance Optimization Tips

1. **Data Caching**: Add caching for frequently requested stocks
2. **Database Indexing**: Ensure indexes are created on `ticker`, `date` columns
3. **Pagination**: Use pagination for large result sets
4. **Lazy Loading**: Load data on demand in the UI

## Troubleshooting

### Port Already in Use
```bash
# Kill process on port 8000
lsof -ti:8000 | xargs kill -9

# Or use different port
python -m uvicorn main:app --port 8001
```

### Database Connection Error
- Ensure `data/stock_data.db` exists in parent directory
- Check database path in `data_service.py`

### CORS Errors
- Backend CORS is configured to allow all origins in dev
- For production, update `main.py` CORS settings

### No Data Returned
- Ensure stocks exist in database
- Check database has data for the ticker
- Verify date range is correct

## Next Steps

1. **ML Integration**: Add machine learning predictions
2. **Portfolio Analysis**: Compare portfolios of multiple stocks
3. **Real-time Updates**: Integrate real-time data feeds
4. **Risk Analysis**: Add VaR, stress testing
5. **Export Reports**: Generate PDF reports
6. **User Accounts**: Add authentication and saved strategies

## Support

For issues or questions:
1. Check API docs at `http://localhost:8000/docs`
2. Review backend logs in terminal
3. Check browser console for frontend errors
4. Verify database connection

---

**Created**: 2024
**Framework**: FastAPI + React
**Database**: SQLite

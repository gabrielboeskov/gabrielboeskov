# GETTING STARTED - Stock Dashboard

## Quick Start (5 minutes)

### Prerequisites
- Python 3.8+
- Node.js 16+
- npm

### Option 1: Using Windows Batch Script

```bash
cd dashboard
run.bat
```

This will automatically:
1. Create virtual environment
2. Install Python dependencies
3. Start FastAPI backend on port 8000
4. Install npm dependencies
5. Start React frontend on port 3000

### Option 2: Manual Setup

**Terminal 1 - Backend:**
```bash
cd dashboard/backend
python -m venv venv
venv\Scripts\activate  # On Windows, or: source venv/bin/activate on Mac/Linux
pip install -r requirements.txt
python -m uvicorn main:app --reload --port 8000
```

**Terminal 2 - Frontend:**
```bash
cd dashboard/frontend
npm install
npm run dev
```

### Access the Application
- **Dashboard**: http://localhost:3000
- **API Docs**: http://localhost:8000/docs
- **API Endpoint**: http://localhost:8000/api

## First Steps

### 1. Health Check
Open http://localhost:8000/docs to see the Swagger API documentation

### 2. Explore Data
1. Go to http://localhost:3000
2. Click "Data Explorer"
3. Search for a stock like "AAPL"
4. Click "Add" to select it
5. View the price chart and metrics

### 3. Analyze Indicators
1. Go to "Analysis"
2. Enter "MSFT"
3. Select indicators (RSI, MACD, Bollinger Bands)
4. Click "Calculate Indicators"
5. Review the technical indicator values

### 4. Run Backtest
1. Go to "Backtesting"
2. Enter ticker "GOOGL"
3. Select strategy "SMA Crossover"
4. Click "Run Backtest"
5. See the results: returns, Sharpe ratio, trades

### 5. Compare Stocks
1. Go to "Compare"
2. Add multiple stocks (AAPL, MSFT, GOOGL)
3. Click "Compare"
4. See side-by-side comparison of metrics

## Testing the API with Python

Run the included test script:

```bash
cd dashboard
python test_api.py
```

This will:
1. Verify API is running
2. Test all major endpoints
3. Show example outputs

## Common Tasks

### Search for Stocks
```python
# Get all S&P 500 stocks
GET /api/stocks?index=SP500&limit=100

# Get by sector
GET /api/stocks?sector=Technology&limit=50
```

### Get Stock Data
```python
# Overview
GET /api/stocks/AAPL/overview

# Price history
GET /api/stocks/AAPL/prices?start_date=2023-01-01&end_date=2024-01-01

# Technical indicators
GET /api/stocks/AAPL/technicals
```

### Calculate Indicators
```python
POST /api/analysis/calculate-indicators
{
  "ticker": "AAPL",
  "indicators": ["rsi", "macd", "bollinger"],
  "start_date": "2023-01-01",
  "end_date": "2024-01-01"
}
```

### Run Backtest
```python
POST /api/backtest/run
{
  "ticker": "AAPL",
  "strategy_name": "sma_crossover",
  "strategy_params": {
    "fast_period": 20,
    "slow_period": 50
  },
  "start_date": "2023-01-01",
  "end_date": "2024-01-01",
  "initial_capital": 10000
}
```

## Troubleshooting

### "Port 8000 already in use"
```bash
# Find and kill process using port 8000
lsof -ti:8000 | xargs kill -9

# Or use different port
python -m uvicorn main:app --port 8001
```

### "npm install fails"
```bash
cd dashboard/frontend
rm -rf node_modules package-lock.json
npm install
```

### "No stocks found in database"
The database should be at `data/stock_data.db` relative to the dashboard folder. Ensure your data loading process has been completed.

### "CORS errors in browser"
Backend CORS is configured for development. Edit `dashboard/backend/main.py` if needed:
```python
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],  # Specify frontend URL
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
```

## Project Structure

```
dashboard/
├── README.md                      # Full documentation
├── GETTING_STARTED.md            # This file
├── run.bat                        # Windows startup script
├── run.sh                         # Mac/Linux startup script
├── test_api.py                    # API testing script
│
├── backend/
│   ├── main.py                    # FastAPI application
│   ├── schemas.py                 # Pydantic models
│   ├── requirements.txt           # Python dependencies
│   └── services/
│       ├── data_service.py        # Database queries
│       ├── analysis_service.py    # Technical indicators
│       └── backtest_service.py    # Backtesting engine
│
└── frontend/
    ├── package.json               # Node dependencies
    ├── vite.config.js             # Vite configuration
    ├── index.html                 # HTML entry point
    └── src/
        ├── main.jsx               # React entry point
        ├── App.jsx                # Main app component
        ├── index.css              # Tailwind styles
        ├── pages/
        │   ├── OverviewPage.jsx   # Dashboard home
        │   ├── DataExplorer.jsx   # Stock search & view
        │   ├── AnalysisPage.jsx   # Indicator calculations
        │   ├── BacktestPage.jsx   # Strategy testing
        │   └── ComparisonPage.jsx # Multi-stock comparison
        └── components/
            ├── DashboardLayout.jsx    # Main layout
            ├── StockSelector.jsx      # Search widget
            ├── PriceChart.jsx         # Chart component
            ├── StockMetrics.jsx       # Metrics display
            └── BacktestResults.jsx    # Results display
```

## Next Steps

1. **Add more strategies** to backtesting (Momentum, Reversal, etc.)
2. **Integrate real-time data** for live charts
3. **Add portfolio tracking** to combine multiple stocks
4. **Export reports** as PDF or Excel
5. **Add machine learning** predictions
6. **Database optimization** for faster queries
7. **Authentication** for multi-user support

## Documentation

- **API Documentation**: http://localhost:8000/docs (Swagger)
- **Full README**: See `dashboard/README.md`
- **Code Comments**: Check individual Python and React files

## Support Resources

1. **FastAPI Docs**: https://fastapi.tiangolo.com
2. **React Docs**: https://react.dev
3. **Recharts**: https://recharts.org
4. **Tailwind CSS**: https://tailwindcss.com

## Tips & Tricks

### Faster Development
- Keep both terminals open for hot-reload
- Use Swagger UI for API testing: http://localhost:8000/docs
- Check browser console for frontend errors

### Better Backtest Results
- Use 1-2 year data minimum for statistical significance
- Test multiple parameter combinations
- Compare different strategies on the same stock

### Stock Selection
- Filter by sector for focused analysis
- Compare within same industry
- Look at 52-week highs/lows for trend context

---

**Ready to start? Open http://localhost:3000 and explore!**

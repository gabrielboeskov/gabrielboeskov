"""
FastAPI backend for stock dashboard, analysis, and backtesting.
"""

from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
import logging
from datetime import datetime, timedelta
from pathlib import Path
import sys

# Add parent directory to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent.parent))

from dashboard.backend.services.data_service import DataService
from dashboard.backend.services.analysis_service import AnalysisService
from dashboard.backend.services.backtest_service import BacktestService
from dashboard.backend.schemas import (
    StockOverviewResponse,
    PriceDataResponse,
    TechnicalAnalysisRequest,
    BacktestRequest,
    BacktestResponse
)

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize FastAPI
app = FastAPI(
    title="Stock Dashboard API",
    description="Data exploration, analysis, and backtesting API",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
data_service = DataService()
analysis_service = AnalysisService()
backtest_service = BacktestService()


# ==================== DATA ENDPOINTS ====================

@app.get("/api/stocks", response_model=list[dict])
async def get_all_stocks(
    index: str = Query(None, description="Filter by index (SP500, STOXX600)"),
    sector: str = Query(None, description="Filter by sector"),
    limit: int = Query(500, description="Maximum results")
):
    """Get list of all available stocks with filtering options."""
    try:
        stocks = data_service.get_stocks(index=index, sector=sector, limit=limit)
        return stocks
    except Exception as e:
        logger.error(f"Error fetching stocks: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stocks/{ticker}/overview", response_model=dict)
async def get_stock_overview(ticker: str):
    """Get comprehensive stock overview: fundamentals, latest price, technicals."""
    try:
        overview = data_service.get_stock_overview(ticker)
        if not overview:
            raise HTTPException(status_code=404, detail=f"Stock {ticker} not found")
        return overview
    except Exception as e:
        logger.error(f"Error fetching overview for {ticker}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stocks/{ticker}/prices")
async def get_price_data(
    ticker: str,
    start_date: str = Query(None, description="Start date (YYYY-MM-DD)"),
    end_date: str = Query(None, description="End date (YYYY-MM-DD)"),
    limit: int = Query(500, description="Max records")
):
    """Get OHLCV price data for a stock."""
    try:
        prices = data_service.get_price_data(
            ticker,
            start_date=start_date,
            end_date=end_date,
            limit=limit
        )
        return {"ticker": ticker, "prices": prices}
    except Exception as e:
        logger.error(f"Error fetching prices for {ticker}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stocks/{ticker}/technicals")
async def get_technical_data(
    ticker: str,
    start_date: str = Query(None),
    end_date: str = Query(None),
    limit: int = Query(500)
):
    """Get technical indicators for a stock."""
    try:
        technicals = data_service.get_technical_data(
            ticker,
            start_date=start_date,
            end_date=end_date,
            limit=limit
        )
        return {"ticker": ticker, "technicals": technicals}
    except Exception as e:
        logger.error(f"Error fetching technicals for {ticker}: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/stocks/compare")
async def compare_stocks(tickers: list[str] = Query(..., description="List of tickers to compare")):
    """Compare multiple stocks side-by-side."""
    try:
        comparison = data_service.compare_stocks(tickers)
        return comparison
    except Exception as e:
        logger.error(f"Error comparing stocks: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== ANALYSIS ENDPOINTS ====================

@app.post("/api/analysis/calculate-indicators")
async def calculate_indicators(request: TechnicalAnalysisRequest):
    """Calculate custom technical indicators."""
    try:
        results = analysis_service.calculate_indicators(
            ticker=request.ticker,
            start_date=request.start_date,
            end_date=request.end_date,
            indicators=request.indicators
        )
        return results
    except Exception as e:
        logger.error(f"Error calculating indicators: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analysis/correlation")
async def analyze_correlation(tickers: list[str] = Query(...)):
    """Calculate correlation matrix between stocks."""
    try:
        correlation = analysis_service.calculate_correlation(tickers)
        return correlation
    except Exception as e:
        logger.error(f"Error calculating correlation: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/analysis/moving-averages")
async def get_moving_averages(
    ticker: str = Query(...),
    periods: list[int] = Query(...)
):
    """Calculate moving averages for custom periods."""
    try:
        ma_data = analysis_service.calculate_moving_averages(ticker, periods)
        return ma_data
    except Exception as e:
        logger.error(f"Error calculating moving averages: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== BACKTESTING ENDPOINTS ====================

@app.post("/api/backtest/run", response_model=BacktestResponse)
async def run_backtest(request: BacktestRequest):
    """Run backtest for a trading strategy."""
    try:
        results = backtest_service.run_backtest(request)
        return results
    except Exception as e:
        logger.error(f"Error running backtest: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/backtest/optimize")
async def optimize_strategy(
    ticker: str = Query(...),
    strategy: str = Query(...),
    param_ranges: dict = Query(...)
):
    """Optimize strategy parameters using backtesting."""
    try:
        results = backtest_service.optimize_parameters(ticker, strategy, param_ranges)
        return results
    except Exception as e:
        logger.error(f"Error optimizing strategy: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/api/backtest/compare-strategies")
async def compare_strategies(
    ticker: str = Query(...),
    strategies: list[dict] = Query(...)
):
    """Compare multiple strategies on same stock."""
    try:
        comparison = backtest_service.compare_strategies(ticker, strategies)
        return comparison
    except Exception as e:
        logger.error(f"Error comparing strategies: {e}")
        raise HTTPException(status_code=500, detail=str(e))


# ==================== UTILITY ENDPOINTS ====================

@app.get("/api/health")
async def health_check():
    """Health check endpoint."""
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


@app.get("/api/sectors")
async def get_sectors():
    """Get list of available sectors."""
    try:
        sectors = data_service.get_sectors()
        return sectors
    except Exception as e:
        logger.error(f"Error fetching sectors: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@app.get("/api/indices")
async def get_indices():
    """Get list of available indices."""
    try:
        indices = data_service.get_indices()
        return indices
    except Exception as e:
        logger.error(f"Error fetching indices: {e}")
        raise HTTPException(status_code=500, detail=str(e))


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=True)

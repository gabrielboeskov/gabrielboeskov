"""
API Testing Guide - Examples and Use Cases
"""

import requests
import json
from datetime import datetime, timedelta

BASE_URL = "http://localhost:8000/api"

# ==================== HEALTH CHECK ====================

def health_check():
    """Check if API is running"""
    response = requests.get(f"{BASE_URL}/health")
    print(response.json())

# ==================== DATA ENDPOINTS ====================

def get_all_stocks(index=None, sector=None):
    """Get list of all stocks with optional filtering"""
    params = {}
    if index:
        params['index'] = index
    if sector:
        params['sector'] = sector
    
    response = requests.get(f"{BASE_URL}/stocks", params=params)
    stocks = response.json()
    print(f"Found {len(stocks)} stocks")
    return stocks

def get_stock_overview(ticker):
    """Get comprehensive stock overview"""
    response = requests.get(f"{BASE_URL}/stocks/{ticker}/overview")
    overview = response.json()
    print(json.dumps(overview, indent=2))
    return overview

def get_price_data(ticker, start_date=None, end_date=None):
    """Get historical price data for a stock"""
    params = {}
    if start_date:
        params['start_date'] = start_date
    if end_date:
        params['end_date'] = end_date
    
    response = requests.get(f"{BASE_URL}/stocks/{ticker}/prices", params=params)
    prices = response.json()
    print(f"Retrieved {len(prices.get('prices', []))} price points")
    return prices

def get_technical_data(ticker, start_date=None, end_date=None):
    """Get technical indicators for a stock"""
    params = {}
    if start_date:
        params['start_date'] = start_date
    if end_date:
        params['end_date'] = end_date
    
    response = requests.get(f"{BASE_URL}/stocks/{ticker}/technicals", params=params)
    technicals = response.json()
    print(f"Retrieved {len(technicals.get('technicals', []))} technical data points")
    return technicals

def compare_stocks(tickers):
    """Compare multiple stocks"""
    params = {'tickers': tickers}
    response = requests.get(f"{BASE_URL}/stocks/compare", params=params)
    comparison = response.json()
    print(json.dumps(comparison, indent=2))
    return comparison

# ==================== ANALYSIS ENDPOINTS ====================

def calculate_indicators(ticker, indicators):
    """Calculate technical indicators"""
    today = datetime.now()
    one_year_ago = today - timedelta(days=365)
    
    payload = {
        "ticker": ticker,
        "start_date": one_year_ago.strftime("%Y-%m-%d"),
        "end_date": today.strftime("%Y-%m-%d"),
        "indicators": indicators
    }
    
    response = requests.post(f"{BASE_URL}/analysis/calculate-indicators", json=payload)
    results = response.json()
    print(f"Calculated indicators for {results['ticker']}")
    print(f"Data points: {len(results['data'])}")
    return results

def calculate_correlation(tickers):
    """Calculate correlation between stocks"""
    params = {'tickers': tickers}
    response = requests.post(f"{BASE_URL}/analysis/correlation", params=params)
    correlation = response.json()
    print(json.dumps(correlation, indent=2))
    return correlation

# ==================== BACKTESTING ENDPOINTS ====================

def run_backtest(ticker, strategy_name, strategy_params, initial_capital=10000):
    """Run backtest for a strategy"""
    today = datetime.now()
    one_year_ago = today - timedelta(days=365)
    
    payload = {
        "ticker": ticker,
        "strategy_name": strategy_name,
        "strategy_params": strategy_params,
        "start_date": one_year_ago.strftime("%Y-%m-%d"),
        "end_date": today.strftime("%Y-%m-%d"),
        "initial_capital": initial_capital,
        "position_size": 1.0,
        "commission": 0.001
    }
    
    response = requests.post(f"{BASE_URL}/backtest/run", json=payload)
    results = response.json()
    
    metrics = results['metrics']
    print(f"\n=== {strategy_name.upper()} Backtest Results for {ticker} ===")
    print(f"Total Return: {metrics['total_return']:.2%}")
    print(f"Annual Return: {metrics['annual_return']:.2%}")
    print(f"Sharpe Ratio: {metrics['sharpe_ratio']:.2f}")
    print(f"Max Drawdown: {metrics['max_drawdown']:.2%}")
    print(f"Win Rate: {metrics['win_rate']:.2%}")
    print(f"Total Trades: {metrics['total_trades']}")
    print(f"Winning Trades: {metrics['winning_trades']}")
    print(f"Profit Factor: {metrics['profit_factor']:.2f}")
    
    return results

# ==================== UTILITY ENDPOINTS ====================

def get_sectors():
    """Get list of available sectors"""
    response = requests.get(f"{BASE_URL}/sectors")
    sectors = response.json()
    print(f"Available sectors: {', '.join(sectors)}")
    return sectors

def get_indices():
    """Get list of available indices"""
    response = requests.get(f"{BASE_URL}/indices")
    indices = response.json()
    print(f"Available indices: {', '.join(indices)}")
    return indices

# ==================== EXAMPLE USAGE ====================

if __name__ == "__main__":
    print("Stock Dashboard API - Testing Examples")
    print("=" * 50)
    
    # Check if API is running
    try:
        health_check()
    except Exception as e:
        print(f"Error: API not running. Start it with: python -m uvicorn main:app --reload")
        exit(1)
    
    print("\n" + "=" * 50)
    print("EXAMPLE 1: Get all S&P 500 stocks")
    print("=" * 50)
    stocks = get_all_stocks(index="SP500", limit=10)
    
    if stocks:
        ticker = stocks[0]['ticker']
        
        print("\n" + "=" * 50)
        print(f"EXAMPLE 2: Get overview for {ticker}")
        print("=" * 50)
        get_stock_overview(ticker)
        
        print("\n" + "=" * 50)
        print(f"EXAMPLE 3: Get price data for {ticker}")
        print("=" * 50)
        get_price_data(ticker)
        
        print("\n" + "=" * 50)
        print(f"EXAMPLE 4: Calculate indicators for {ticker}")
        print("=" * 50)
        calculate_indicators(ticker, ["rsi", "macd"])
        
        print("\n" + "=" * 50)
        print(f"EXAMPLE 5: Run SMA Crossover backtest for {ticker}")
        print("=" * 50)
        run_backtest(
            ticker=ticker,
            strategy_name="sma_crossover",
            strategy_params={"fast_period": 20, "slow_period": 50},
            initial_capital=10000
        )
    
    print("\n" + "=" * 50)
    print("All examples completed!")
    print("=" * 50)

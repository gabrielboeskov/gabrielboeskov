"""
Example queries for accessing stock data from the SQLite database.
Run these to see how to query your data.
"""

import pandas as pd
from database import get_connection


def example_1_latest_prices():
    """Get latest price for all stocks."""
    conn = get_connection()
    
    df = pd.read_sql_query("""
        SELECT s.ticker, s.name, s.index_name, sp.date, sp.close, sp.volume
        FROM stocks s
        LEFT JOIN stock_prices sp ON s.ticker = sp.ticker
        WHERE (s.ticker, sp.date) IN (
            SELECT ticker, MAX(date) FROM stock_prices GROUP BY ticker
        )
        ORDER BY s.ticker
    """, conn)
    
    conn.close()
    return df


def example_2_pe_ratio_analysis():
    """Find stocks with lowest P/E ratios."""
    conn = get_connection()
    
    df = pd.read_sql_query("""
        SELECT s.ticker, s.name, f.pe_ratio, f.dividend_yield, f.market_cap
        FROM stocks s
        JOIN stock_fundamentals f ON s.ticker = f.ticker
        WHERE f.pe_ratio IS NOT NULL AND f.pe_ratio > 0
        ORDER BY f.pe_ratio ASC
        LIMIT 20
    """, conn)
    
    conn.close()
    return df


def example_3_dividend_stocks():
    """Find high dividend yield stocks."""
    conn = get_connection()
    
    df = pd.read_sql_query("""
        SELECT s.ticker, s.name, f.dividend_yield, f.market_cap
        FROM stocks s
        JOIN stock_fundamentals f ON s.ticker = f.ticker
        WHERE f.dividend_yield IS NOT NULL AND f.dividend_yield > 0.02
        ORDER BY f.dividend_yield DESC
        LIMIT 15
    """, conn)
    
    conn.close()
    return df


def example_4_technical_signals():
    """Get technical indicators for a specific stock."""
    conn = get_connection()
    
    df = pd.read_sql_query("""
        SELECT date, rsi, macd, bb_upper, bb_middle, bb_lower, sma_50, sma_200
        FROM stock_technicals
        WHERE ticker = 'AAPL'
        ORDER BY date DESC
        LIMIT 30
    """, conn)
    
    conn.close()
    return df


def example_5_rsi_overbought():
    """Find stocks with RSI > 70 (potentially overbought)."""
    conn = get_connection()
    
    df = pd.read_sql_query("""
        SELECT DISTINCT st.ticker, st.date, st.rsi
        FROM stock_technicals st
        WHERE (st.ticker, st.date) IN (
            SELECT ticker, MAX(date) FROM stock_technicals GROUP BY ticker
        )
        AND st.rsi > 70
        ORDER BY st.rsi DESC
    """, conn)
    
    conn.close()
    return df


def example_6_analyst_ratings():
    """Get analyst data and ratings."""
    conn = get_connection()
    
    df = pd.read_sql_query("""
        SELECT s.ticker, s.name, a.recommendation_rating, a.target_price, 
               a.number_of_analysts
        FROM stocks s
        LEFT JOIN stock_analyst_data a ON s.ticker = a.ticker
        WHERE a.target_price IS NOT NULL
        ORDER BY a.target_price DESC
        LIMIT 20
    """, conn)
    
    conn.close()
    return df


def example_7_sp500_vs_stoxx600():
    """Compare S&P 500 vs STOXX 600 stocks."""
    conn = get_connection()
    
    df = pd.read_sql_query("""
        SELECT 
            index_name,
            COUNT(*) as total_stocks,
            COUNT(CASE WHEN (ticker) IN (SELECT DISTINCT ticker FROM stock_prices) THEN 1 END) as with_prices,
            COUNT(CASE WHEN (ticker) IN (SELECT DISTINCT ticker FROM stock_fundamentals) THEN 1 END) as with_fundamentals
        FROM stocks
        GROUP BY index_name
    """, conn)
    
    conn.close()
    return df


def example_8_price_trend():
    """Get 30-day price trend for a stock."""
    conn = get_connection()
    
    df = pd.read_sql_query("""
        SELECT date, open, high, low, close, volume
        FROM stock_prices
        WHERE ticker = 'MSFT'
        ORDER BY date DESC
        LIMIT 30
    """, conn)
    
    conn.close()
    return df.sort_values('date')


def example_9_recent_updates():
    """Check when data was last updated for each data type."""
    conn = get_connection()
    
    df = pd.read_sql_query("""
        SELECT data_type, MAX(last_updated) as last_updated, COUNT(*) as ticker_count
        FROM stock_metadata
        WHERE status = 'success'
        GROUP BY data_type
    """, conn)
    
    conn.close()
    return df


def example_10_failed_collections():
    """Check which tickers had collection errors."""
    conn = get_connection()
    
    df = pd.read_sql_query("""
        SELECT ticker, data_type, error_message, last_updated
        FROM stock_metadata
        WHERE status = 'error'
        ORDER BY ticker, data_type
    """, conn)
    
    conn.close()
    return df


def example_11_momentum_stocks():
    """Find stocks with strong momentum (RSI 40-70, MACD positive)."""
    conn = get_connection()
    
    df = pd.read_sql_query("""
        SELECT DISTINCT st.ticker, st.rsi, st.macd
        FROM stock_technicals st
        WHERE (st.ticker, st.date) IN (
            SELECT ticker, MAX(date) FROM stock_technicals GROUP BY ticker
        )
        AND st.rsi BETWEEN 40 AND 70
        AND st.macd > 0
        ORDER BY st.rsi DESC
    """, conn)
    
    conn.close()
    return df


def example_12_european_stocks():
    """Get all STOXX 600 stocks with available fundamentals."""
    conn = get_connection()
    
    df = pd.read_sql_query("""
        SELECT s.ticker, s.name, f.pe_ratio, f.market_cap, f.dividend_yield
        FROM stocks s
        JOIN stock_fundamentals f ON s.ticker = f.ticker
        WHERE s.index_name = 'STOXX Europe 600'
        ORDER BY f.market_cap DESC
        LIMIT 30
    """, conn)
    
    conn.close()
    return df


# Run examples
if __name__ == "__main__":
    examples = [
        ("1. Latest Prices for All Stocks", example_1_latest_prices),
        ("2. Lowest P/E Ratio Stocks", example_2_pe_ratio_analysis),
        ("3. High Dividend Yield Stocks", example_3_dividend_stocks),
        ("4. Technical Indicators for AAPL", example_4_technical_signals),
        ("5. Overbought Stocks (RSI > 70)", example_5_rsi_overbought),
        ("6. Analyst Ratings & Targets", example_6_analyst_ratings),
        ("7. S&P 500 vs STOXX 600 Comparison", example_7_sp500_vs_stoxx600),
        ("8. 30-Day Price Trend (MSFT)", example_8_price_trend),
        ("9. Last Update Status", example_9_recent_updates),
        ("10. Collection Errors", example_10_failed_collections),
        ("11. Momentum Stocks", example_11_momentum_stocks),
        ("12. European Stocks", example_12_european_stocks),
    ]
    
    for title, func in examples:
        print(f"\n{'='*80}")
        print(f"{title}")
        print(f"{'='*80}")
        try:
            df = func()
            print(df.to_string(max_rows=10))
            if len(df) > 10:
                print(f"\n... and {len(df) - 10} more rows")
        except Exception as e:
            print(f"Error running example: {e}")
            print("(Database may not have data yet - run 'python cli.py full-load' first)")

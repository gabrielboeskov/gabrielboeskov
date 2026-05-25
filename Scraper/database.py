"""
SQLite database setup and management for stock data.
"""

import sqlite3
from pathlib import Path
from datetime import datetime
import logging

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

DB_PATH = DATA_DIR / "stock_data.db"

logger = logging.getLogger(__name__)


def get_connection():
    """Get database connection with row factory."""
    conn = sqlite3.connect(str(DB_PATH))
    conn.row_factory = sqlite3.Row
    return conn


def init_database():
    """Initialize database schema."""
    conn = get_connection()
    cursor = conn.cursor()

    try:
        # Stocks table - master list of all tickers
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stocks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticker TEXT UNIQUE NOT NULL,
                name TEXT,
                index_name TEXT,
                region TEXT,
                sector TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Stock prices - OHLCV data
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_prices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticker TEXT NOT NULL,
                date TEXT NOT NULL,
                open REAL,
                high REAL,
                low REAL,
                close REAL,
                volume INTEGER,
                adj_close REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(ticker, date),
                FOREIGN KEY(ticker) REFERENCES stocks(ticker)
            )
        """)

        # Stock fundamentals - PE, market cap, dividend, etc.
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_fundamentals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticker TEXT UNIQUE NOT NULL,
                market_cap INTEGER,
                pe_ratio REAL,
                dividend_yield REAL,
                eps REAL,
                earnings_date TEXT,
                revenue REAL,
                profit_margin REAL,
                debt_to_equity REAL,
                roe REAL,
                current_ratio REAL,
                fifty_two_week_high REAL,
                fifty_two_week_low REAL,
                avg_volume INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(ticker) REFERENCES stocks(ticker)
            )
        """)

        # Stock technicals - indicators calculated from price data
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_technicals (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticker TEXT NOT NULL,
                date TEXT NOT NULL,
                rsi REAL,
                macd REAL,
                macd_signal REAL,
                macd_diff REAL,
                bb_upper REAL,
                bb_middle REAL,
                bb_lower REAL,
                sma_20 REAL,
                sma_50 REAL,
                sma_200 REAL,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(ticker, date),
                FOREIGN KEY(ticker) REFERENCES stocks(ticker)
            )
        """)

        # Analyst data - ratings and recommendations
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_analyst_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticker TEXT UNIQUE NOT NULL,
                recommendation_rating TEXT,
                number_of_analysts INTEGER,
                target_price REAL,
                number_of_buy INTEGER,
                number_of_hold INTEGER,
                number_of_sell INTEGER,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY(ticker) REFERENCES stocks(ticker)
            )
        """)

        # Metadata - track last updated timestamps per ticker per data type
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS stock_metadata (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ticker TEXT NOT NULL,
                data_type TEXT NOT NULL,
                last_updated TIMESTAMP,
                update_frequency TEXT,
                status TEXT DEFAULT 'success',
                error_message TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(ticker, data_type),
                FOREIGN KEY(ticker) REFERENCES stocks(ticker)
            )
        """)

        # Create indexes for performance
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_stock_prices_ticker_date ON stock_prices(ticker, date)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_stock_technicals_ticker_date ON stock_technicals(ticker, date)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_stock_metadata_ticker_type ON stock_metadata(ticker, data_type)")
        cursor.execute("CREATE INDEX IF NOT EXISTS idx_stock_metadata_last_updated ON stock_metadata(data_type, last_updated)")

        conn.commit()
        logger.info(f"Database initialized at {DB_PATH}")

    except Exception as e:
        logger.error(f"Database initialization error: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


def insert_stock(ticker, name, index_name, region, sector=None):
    """Insert or update a stock in the database."""
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT OR REPLACE INTO stocks (ticker, name, index_name, region, sector, updated_at)
            VALUES (?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (ticker, name, index_name, region, sector))

        conn.commit()
    except Exception as e:
        logger.error(f"Error inserting stock {ticker}: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


def insert_price_data(ticker, prices_df):
    """Insert price data from a DataFrame. Skips duplicates."""
    conn = get_connection()
    cursor = conn.cursor()

    try:
        for _, row in prices_df.iterrows():
            cursor.execute("""
                INSERT OR IGNORE INTO stock_prices 
                (ticker, date, open, high, low, close, volume, adj_close)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                ticker,
                row['Date'].strftime('%Y-%m-%d') if hasattr(row['Date'], 'strftime') else row['Date'],
                row['Open'],
                row['High'],
                row['Low'],
                row['Close'],
                int(row['Volume']) if row['Volume'] else None,
                row.get('Adj Close', row['Close'])
            ))

        conn.commit()
        logger.info(f"Inserted {len(prices_df)} price records for {ticker}")

    except Exception as e:
        logger.error(f"Error inserting prices for {ticker}: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


def insert_fundamentals(ticker, fundamentals_dict):
    """Insert or update fundamentals data."""
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT OR REPLACE INTO stock_fundamentals
            (ticker, market_cap, pe_ratio, dividend_yield, eps, earnings_date,
             revenue, profit_margin, debt_to_equity, roe, current_ratio,
             fifty_two_week_high, fifty_two_week_low, avg_volume, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            ticker,
            fundamentals_dict.get('market_cap'),
            fundamentals_dict.get('pe_ratio'),
            fundamentals_dict.get('dividend_yield'),
            fundamentals_dict.get('eps'),
            fundamentals_dict.get('earnings_date'),
            fundamentals_dict.get('revenue'),
            fundamentals_dict.get('profit_margin'),
            fundamentals_dict.get('debt_to_equity'),
            fundamentals_dict.get('roe'),
            fundamentals_dict.get('current_ratio'),
            fundamentals_dict.get('fifty_two_week_high'),
            fundamentals_dict.get('fifty_two_week_low'),
            fundamentals_dict.get('avg_volume')
        ))

        conn.commit()
        logger.info(f"Inserted fundamentals for {ticker}")

    except Exception as e:
        logger.error(f"Error inserting fundamentals for {ticker}: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


def insert_analyst_data(ticker, analyst_dict):
    """Insert or update analyst data."""
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT OR REPLACE INTO stock_analyst_data
            (ticker, recommendation_rating, number_of_analysts, target_price,
             number_of_buy, number_of_hold, number_of_sell, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (
            ticker,
            analyst_dict.get('recommendation_rating'),
            analyst_dict.get('number_of_analysts'),
            analyst_dict.get('target_price'),
            analyst_dict.get('number_of_buy'),
            analyst_dict.get('number_of_hold'),
            analyst_dict.get('number_of_sell')
        ))

        conn.commit()
        logger.info(f"Inserted analyst data for {ticker}")

    except Exception as e:
        logger.error(f"Error inserting analyst data for {ticker}: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


def insert_technicals(ticker, technicals_df):
    """Insert technical indicators from a DataFrame."""
    conn = get_connection()
    cursor = conn.cursor()

    try:
        for _, row in technicals_df.iterrows():
            cursor.execute("""
                INSERT OR REPLACE INTO stock_technicals
                (ticker, date, rsi, macd, macd_signal, macd_diff,
                 bb_upper, bb_middle, bb_lower, sma_20, sma_50, sma_200)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """, (
                ticker,
                row['Date'].strftime('%Y-%m-%d') if hasattr(row['Date'], 'strftime') else row['Date'],
                row.get('RSI'),
                row.get('MACD'),
                row.get('MACD_Signal'),
                row.get('MACD_Diff'),
                row.get('BB_Upper'),
                row.get('BB_Middle'),
                row.get('BB_Lower'),
                row.get('SMA_20'),
                row.get('SMA_50'),
                row.get('SMA_200')
            ))

        conn.commit()
        logger.info(f"Inserted {len(technicals_df)} technical records for {ticker}")

    except Exception as e:
        logger.error(f"Error inserting technicals for {ticker}: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


def update_metadata(ticker, data_type, status='success', error_message=None, frequency='daily'):
    """Update metadata for a ticker/data_type combination."""
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            INSERT OR REPLACE INTO stock_metadata
            (ticker, data_type, last_updated, update_frequency, status, error_message, created_at)
            VALUES (?, ?, CURRENT_TIMESTAMP, ?, ?, ?, CURRENT_TIMESTAMP)
        """, (ticker, data_type, frequency, status, error_message))

        conn.commit()

    except Exception as e:
        logger.error(f"Error updating metadata for {ticker}/{data_type}: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()


def get_last_updated(ticker, data_type):
    """Get the last updated timestamp for a ticker/data_type."""
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT last_updated FROM stock_metadata
            WHERE ticker = ? AND data_type = ?
        """, (ticker, data_type))

        result = cursor.fetchone()
        return result['last_updated'] if result else None

    finally:
        conn.close()


def get_tickers_needing_update(data_type, frequency_hours):
    """Get tickers that need updating based on frequency and last_updated timestamp."""
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(f"""
            SELECT DISTINCT s.ticker FROM stocks s
            LEFT JOIN stock_metadata m ON s.ticker = m.ticker AND m.data_type = ?
            WHERE m.last_updated IS NULL 
               OR datetime(m.last_updated) <= datetime('now', '-{frequency_hours} hours')
        """, (data_type,))

        return [row['ticker'] for row in cursor.fetchall()]

    finally:
        conn.close()


def get_latest_price_date(ticker):
    """Get the latest price date for a ticker."""
    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT MAX(date) as latest_date FROM stock_prices
            WHERE ticker = ?
        """, (ticker,))

        result = cursor.fetchone()
        return result['latest_date'] if result and result['latest_date'] else None

    finally:
        conn.close()


if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    init_database()

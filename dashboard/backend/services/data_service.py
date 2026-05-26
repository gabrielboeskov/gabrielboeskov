"""
Data access and retrieval service.
"""

import sqlite3
from pathlib import Path
from typing import List, Optional, Dict, Any
import logging
from datetime import datetime, timedelta
import pandas as pd

logger = logging.getLogger(__name__)

# Database path - connect to existing stock data
DB_PATH = Path(__file__).parent.parent.parent.parent / "data" / "stock_data.db"


class DataService:
    """Service for accessing stock data from SQLite."""

    def __init__(self):
        self.db_path = DB_PATH

    def _get_connection(self):
        """Get database connection."""
        conn = sqlite3.connect(str(self.db_path))
        conn.row_factory = sqlite3.Row
        return conn

    def get_stocks(
        self,
        index: Optional[str] = None,
        sector: Optional[str] = None,
        limit: int = 500
    ) -> List[Dict[str, Any]]:
        """Get list of stocks with optional filtering."""
        try:
            conn = self._get_connection()
            query = "SELECT * FROM stocks WHERE 1=1"
            params = []

            if index:
                query += " AND index_name = ?"
                params.append(index)

            if sector:
                query += " AND sector = ?"
                params.append(sector)

            query += f" LIMIT {limit}"

            cursor = conn.cursor()
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()

            return [dict(row) for row in rows]
        except Exception as e:
            logger.error(f"Error fetching stocks: {e}")
            raise

    def get_stock_overview(self, ticker: str) -> Dict[str, Any]:
        """Get comprehensive overview of a stock."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            # Get basic stock info
            cursor.execute("SELECT * FROM stocks WHERE ticker = ?", (ticker,))
            stock = dict(cursor.fetchone() or {})

            if not stock:
                return None

            # Get latest price
            cursor.execute(
                """SELECT * FROM stock_prices 
                   WHERE ticker = ? 
                   ORDER BY date DESC LIMIT 1""",
                (ticker,)
            )
            latest_price = cursor.fetchone()

            # Get previous day price for change calculation
            cursor.execute(
                """SELECT * FROM stock_prices 
                   WHERE ticker = ? 
                   ORDER BY date DESC LIMIT 2""",
                (ticker,)
            )
            prices = cursor.fetchall()

            # Calculate price change
            if len(prices) >= 2:
                current = dict(prices[0])
                previous = dict(prices[1])
                price_change = current['close'] - previous['close']
                price_change_percent = (price_change / previous['close']) * 100
            else:
                current = dict(prices[0]) if prices else {}
                price_change = 0
                price_change_percent = 0

            # Get fundamentals
            cursor.execute("SELECT * FROM stock_fundamentals WHERE ticker = ?", (ticker,))
            fundamentals = dict(cursor.fetchone() or {})

            # Get latest technicals
            cursor.execute(
                """SELECT * FROM stock_technicals 
                   WHERE ticker = ? 
                   ORDER BY date DESC LIMIT 1""",
                (ticker,)
            )
            technicals = dict(cursor.fetchone() or {})

            # Get analyst data
            cursor.execute("SELECT * FROM stock_analyst_data WHERE ticker = ?", (ticker,))
            analyst = dict(cursor.fetchone() or {})

            conn.close()

            return {
                "ticker": ticker,
                "name": stock.get('name'),
                "sector": stock.get('sector'),
                "index": stock.get('index_name'),
                "price": current.get('close', 0),
                "change": price_change,
                "change_percent": price_change_percent,
                "fundamentals": {k: v for k, v in fundamentals.items() if k != 'ticker'},
                "latest_technicals": {k: v for k, v in technicals.items() if k not in ('ticker', 'id')},
                "analyst_data": {k: v for k, v in analyst.items() if k not in ('ticker', 'id')},
            }
        except Exception as e:
            logger.error(f"Error fetching overview for {ticker}: {e}")
            raise

    def get_price_data(
        self,
        ticker: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 500
    ) -> List[Dict[str, Any]]:
        """Get historical price data."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            query = "SELECT * FROM stock_prices WHERE ticker = ?"
            params = [ticker]

            if start_date:
                query += " AND date >= ?"
                params.append(start_date)

            if end_date:
                query += " AND date <= ?"
                params.append(end_date)

            query += " ORDER BY date DESC LIMIT ?"
            params.append(limit)

            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()

            return [dict(row) for row in reversed(rows)]  # Reverse to chronological order
        except Exception as e:
            logger.error(f"Error fetching prices for {ticker}: {e}")
            raise

    def get_technical_data(
        self,
        ticker: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        limit: int = 500
    ) -> List[Dict[str, Any]]:
        """Get technical indicator data."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()

            query = "SELECT * FROM stock_technicals WHERE ticker = ?"
            params = [ticker]

            if start_date:
                query += " AND date >= ?"
                params.append(start_date)

            if end_date:
                query += " AND date <= ?"
                params.append(end_date)

            query += " ORDER BY date DESC LIMIT ?"
            params.append(limit)

            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()

            return [dict(row) for row in reversed(rows)]
        except Exception as e:
            logger.error(f"Error fetching technicals for {ticker}: {e}")
            raise

    def compare_stocks(self, tickers: List[str]) -> Dict[str, Any]:
        """Compare multiple stocks."""
        try:
            comparisons = {}
            for ticker in tickers:
                comparisons[ticker] = self.get_stock_overview(ticker)
            return comparisons
        except Exception as e:
            logger.error(f"Error comparing stocks: {e}")
            raise

    def get_sectors(self) -> List[str]:
        """Get list of unique sectors."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT sector FROM stocks WHERE sector IS NOT NULL ORDER BY sector")
            rows = cursor.fetchall()
            conn.close()
            return [row[0] for row in rows if row[0]]
        except Exception as e:
            logger.error(f"Error fetching sectors: {e}")
            raise

    def get_indices(self) -> List[str]:
        """Get list of unique indices."""
        try:
            conn = self._get_connection()
            cursor = conn.cursor()
            cursor.execute("SELECT DISTINCT index_name FROM stocks WHERE index_name IS NOT NULL ORDER BY index_name")
            rows = cursor.fetchall()
            conn.close()
            return [row[0] for row in rows if row[0]]
        except Exception as e:
            logger.error(f"Error fetching indices: {e}")
            raise

    def get_price_dataframe(
        self,
        ticker: str,
        start_date: Optional[str] = None,
        end_date: Optional[str] = None
    ) -> pd.DataFrame:
        """Get price data as pandas DataFrame (for analysis)."""
        try:
            conn = self._get_connection()
            
            query = "SELECT date, open, high, low, close, adj_close, volume FROM stock_prices WHERE ticker = ?"
            params = [ticker]

            if start_date:
                query += " AND date >= ?"
                params.append(start_date)

            if end_date:
                query += " AND date <= ?"
                params.append(end_date)

            query += " ORDER BY date"

            df = pd.read_sql_query(query, conn, params=params)
            df['date'] = pd.to_datetime(df['date'])
            df.set_index('date', inplace=True)
            conn.close()

            return df
        except Exception as e:
            logger.error(f"Error fetching price dataframe for {ticker}: {e}")
            raise

"""
Analysis service for technical indicators and statistical analysis.
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
import logging
from scipy import stats

logger = logging.getLogger(__name__)


class AnalysisService:
    """Service for technical analysis and statistical calculations."""

    def __init__(self):
        pass

    def calculate_indicators(
        self,
        ticker: str,
        start_date: Optional[str],
        end_date: Optional[str],
        indicators: List[str]
    ) -> Dict[str, Any]:
        """Calculate custom technical indicators."""
        from dashboard.backend.services.data_service import DataService
        
        data_service = DataService()
        df = data_service.get_price_dataframe(ticker, start_date, end_date)

        results = {"ticker": ticker, "data": []}

        for indicator in indicators:
            if indicator.lower() == "rsi":
                df["RSI"] = self._calculate_rsi(df["close"])
            elif indicator.lower() == "macd":
                df["MACD"], df["MACD_Signal"], df["MACD_Diff"] = self._calculate_macd(df["close"])
            elif indicator.lower() == "bollinger":
                df["BB_Upper"], df["BB_Middle"], df["BB_Lower"] = self._calculate_bollinger_bands(df["close"])
            elif indicator.lower() == "sma":
                df["SMA_20"] = df["close"].rolling(window=20).mean()
                df["SMA_50"] = df["close"].rolling(window=50).mean()
                df["SMA_200"] = df["close"].rolling(window=200).mean()
            elif indicator.lower() == "ema":
                df["EMA_12"] = df["close"].ewm(span=12).mean()
                df["EMA_26"] = df["close"].ewm(span=26).mean()
            elif indicator.lower() == "atr":
                df["ATR"] = self._calculate_atr(df)
            elif indicator.lower() == "stochastic":
                df["Stoch_K"], df["Stoch_D"] = self._calculate_stochastic(df)

        # Convert to list of dicts for JSON serialization
        for idx, row in df.iterrows():
            row_dict = {"date": idx.strftime("%Y-%m-%d")}
            row_dict.update({
                col: (float(val) if pd.notna(val) else None)
                for col, val in row.items()
            })
            results["data"].append(row_dict)

        return results

    def calculate_correlation(self, tickers: List[str]) -> Dict[str, Any]:
        """Calculate correlation matrix between stocks."""
        from dashboard.backend.services.data_service import DataService
        
        data_service = DataService()
        returns_data = {}

        for ticker in tickers:
            try:
                df = data_service.get_price_dataframe(ticker)
                returns_data[ticker] = df["close"].pct_change()
            except Exception as e:
                logger.warning(f"Could not fetch data for {ticker}: {e}")
                continue

        if not returns_data:
            raise ValueError("No valid ticker data available")

        # Create correlation matrix
        returns_df = pd.DataFrame(returns_data)
        correlation_matrix = returns_df.corr().values.tolist()

        return {
            "tickers": list(returns_data.keys()),
            "correlation_matrix": correlation_matrix
        }

    def calculate_moving_averages(
        self,
        ticker: str,
        periods: List[int]
    ) -> Dict[str, Any]:
        """Calculate moving averages for custom periods."""
        from dashboard.backend.services.data_service import DataService
        
        data_service = DataService()
        df = data_service.get_price_dataframe(ticker)

        results = {"ticker": ticker, "data": []}

        for period in periods:
            df[f"SMA_{period}"] = df["close"].rolling(window=period).mean()

        for idx, row in df.iterrows():
            row_dict = {"date": idx.strftime("%Y-%m-%d"), "close": float(row["close"])}
            for period in periods:
                val = row.get(f"SMA_{period}")
                row_dict[f"SMA_{period}"] = float(val) if pd.notna(val) else None
            results["data"].append(row_dict)

        return results

    @staticmethod
    def _calculate_rsi(prices: pd.Series, period: int = 14) -> pd.Series:
        """Calculate RSI (Relative Strength Index)."""
        delta = prices.diff()
        gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / loss
        rsi = 100 - (100 / (1 + rs))
        return rsi

    @staticmethod
    def _calculate_macd(prices: pd.Series) -> tuple:
        """Calculate MACD (Moving Average Convergence Divergence)."""
        ema_12 = prices.ewm(span=12).mean()
        ema_26 = prices.ewm(span=26).mean()
        macd = ema_12 - ema_26
        signal = macd.ewm(span=9).mean()
        macd_diff = macd - signal
        return macd, signal, macd_diff

    @staticmethod
    def _calculate_bollinger_bands(prices: pd.Series, period: int = 20, std_dev: int = 2) -> tuple:
        """Calculate Bollinger Bands."""
        sma = prices.rolling(window=period).mean()
        std = prices.rolling(window=period).std()
        upper = sma + (std * std_dev)
        lower = sma - (std * std_dev)
        return upper, sma, lower

    @staticmethod
    def _calculate_atr(df: pd.DataFrame, period: int = 14) -> pd.Series:
        """Calculate ATR (Average True Range)."""
        high_low = df["high"] - df["low"]
        high_close = abs(df["high"] - df["close"].shift())
        low_close = abs(df["low"] - df["close"].shift())
        true_range = pd.concat([high_low, high_close, low_close], axis=1).max(axis=1)
        atr = true_range.rolling(period).mean()
        return atr

    @staticmethod
    def _calculate_stochastic(df: pd.DataFrame, period: int = 14, smooth: int = 3) -> tuple:
        """Calculate Stochastic Oscillator."""
        low_min = df["low"].rolling(window=period).min()
        high_max = df["high"].rolling(window=period).max()
        k_percent = 100 * ((df["close"] - low_min) / (high_max - low_min))
        k_percent = k_percent.rolling(window=smooth).mean()
        d_percent = k_percent.rolling(window=smooth).mean()
        return k_percent, d_percent

    @staticmethod
    def calculate_returns(prices: pd.Series) -> pd.Series:
        """Calculate daily returns."""
        return prices.pct_change()

    @staticmethod
    def calculate_volatility(prices: pd.Series, period: int = 20) -> float:
        """Calculate annualized volatility."""
        returns = prices.pct_change()
        volatility = returns.std() * np.sqrt(252)
        return float(volatility)

    @staticmethod
    def calculate_sharpe_ratio(prices: pd.Series, risk_free_rate: float = 0.02) -> float:
        """Calculate Sharpe Ratio."""
        returns = prices.pct_change()
        excess_returns = returns.mean() * 252 - risk_free_rate
        volatility = returns.std() * np.sqrt(252)
        sharpe = excess_returns / volatility if volatility != 0 else 0
        return float(sharpe)

    @staticmethod
    def calculate_max_drawdown(prices: pd.Series) -> float:
        """Calculate maximum drawdown."""
        cumulative = (1 + prices.pct_change()).cumprod()
        running_max = cumulative.expanding().max()
        drawdown = (cumulative - running_max) / running_max
        max_drawdown = drawdown.min()
        return float(max_drawdown)

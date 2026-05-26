"""
Configuration file for dashboard settings
"""

import os
from pathlib import Path

# Database configuration
BASE_DIR = Path(__file__).resolve().parent.parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "stock_data.db"

# API Configuration
API_HOST = os.getenv("API_HOST", "0.0.0.0")
API_PORT = int(os.getenv("API_PORT", 8000))
API_DEBUG = os.getenv("API_DEBUG", "True") == "True"

# CORS Configuration
CORS_ORIGINS = [
    "http://localhost:3000",
    "http://localhost:5173",
    "http://127.0.0.1:3000",
    "http://127.0.0.1:5173",
]

# Backtesting Configuration
BACKTEST_CONFIG = {
    "default_initial_capital": 10000,
    "default_commission": 0.001,  # 0.1%
    "default_position_size": 1.0,
}

# Analysis Configuration
ANALYSIS_CONFIG = {
    "rsi_period": 14,
    "macd_fast": 12,
    "macd_slow": 26,
    "macd_signal": 9,
    "bollinger_period": 20,
    "bollinger_std_dev": 2,
}

# Available Strategies
AVAILABLE_STRATEGIES = {
    "sma_crossover": {
        "name": "SMA Crossover",
        "params": {
            "fast_period": {"default": 20, "min": 5, "max": 100},
            "slow_period": {"default": 50, "min": 20, "max": 200},
        }
    },
    "rsi": {
        "name": "RSI Oversold/Overbought",
        "params": {
            "period": {"default": 14, "min": 5, "max": 50},
            "lower_threshold": {"default": 30, "min": 10, "max": 50},
            "upper_threshold": {"default": 70, "min": 50, "max": 90},
        }
    },
    "bollinger": {
        "name": "Bollinger Bands Breakout",
        "params": {
            "period": {"default": 20, "min": 10, "max": 50},
            "std_dev": {"default": 2, "min": 1, "max": 4},
        }
    },
    "macd": {
        "name": "MACD Crossover",
        "params": {
            "fast": {"default": 12, "min": 5, "max": 30},
            "slow": {"default": 26, "min": 20, "max": 50},
            "signal": {"default": 9, "min": 5, "max": 20},
        }
    }
}

# Data Limits
DATA_LIMITS = {
    "max_stocks_per_query": 500,
    "max_price_points": 2000,
    "max_backtest_years": 10,
}

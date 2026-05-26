"""
Pydantic schemas for request/response validation.
"""

from pydantic import BaseModel
from typing import Optional, List, Dict, Any
from datetime import datetime


# ==================== DATA SCHEMAS ====================

class StockInfo(BaseModel):
    ticker: str
    name: str
    sector: Optional[str] = None
    index_name: Optional[str] = None
    region: Optional[str] = None


class PricePoint(BaseModel):
    date: str
    open: float
    high: float
    low: float
    close: float
    adj_close: float
    volume: int


class Fundamental(BaseModel):
    market_cap: Optional[float] = None
    pe_ratio: Optional[float] = None
    dividend_yield: Optional[float] = None
    eps: Optional[float] = None
    earnings_date: Optional[str] = None
    revenue: Optional[float] = None
    profit_margin: Optional[float] = None
    debt_to_equity: Optional[float] = None
    roe: Optional[float] = None
    current_ratio: Optional[float] = None
    fifty_two_week_high: Optional[float] = None
    fifty_two_week_low: Optional[float] = None
    avg_volume: Optional[int] = None


class TechnicalData(BaseModel):
    date: str
    rsi: Optional[float] = None
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    macd_diff: Optional[float] = None
    bb_upper: Optional[float] = None
    bb_middle: Optional[float] = None
    bb_lower: Optional[float] = None
    sma_20: Optional[float] = None
    sma_50: Optional[float] = None
    sma_200: Optional[float] = None


class AnalystData(BaseModel):
    recommendation_rating: Optional[str] = None
    number_of_analysts: Optional[int] = None
    target_price: Optional[float] = None
    number_of_buy: Optional[int] = None
    number_of_hold: Optional[int] = None
    number_of_sell: Optional[int] = None


class StockOverviewResponse(BaseModel):
    ticker: str
    name: str
    price: float
    change: float
    change_percent: float
    fundamentals: Fundamental
    latest_technicals: TechnicalData
    analyst_data: AnalystData


class PriceDataResponse(BaseModel):
    ticker: str
    prices: List[PricePoint]


# ==================== ANALYSIS SCHEMAS ====================

class TechnicalAnalysisRequest(BaseModel):
    ticker: str
    start_date: Optional[str] = None
    end_date: Optional[str] = None
    indicators: List[str]  # ['rsi', 'macd', 'bollinger', 'sma']


class TechnicalAnalysisResponse(BaseModel):
    ticker: str
    data: List[Dict[str, Any]]


class CorrelationResponse(BaseModel):
    tickers: List[str]
    correlation_matrix: List[List[float]]


# ==================== BACKTESTING SCHEMAS ====================

class TradeSignal(BaseModel):
    date: str
    ticker: str
    signal: str  # 'buy', 'sell', 'hold'
    price: float
    reason: Optional[str] = None


class BacktestRequest(BaseModel):
    ticker: str
    strategy_name: str
    strategy_params: Dict[str, Any]
    start_date: str
    end_date: str
    initial_capital: float = 10000
    position_size: float = 1.0  # 1.0 = 100% of capital per position
    commission: float = 0.001  # 0.1%
    tickers: Optional[List[str]] = None  # For multi-asset strategies


class Trade(BaseModel):
    entry_date: str
    exit_date: Optional[str] = None
    entry_price: float
    exit_price: Optional[float] = None
    quantity: float
    side: str  # 'long' or 'short'
    pnl: Optional[float] = None
    pnl_percent: Optional[float] = None
    commission: float
    status: str  # 'open' or 'closed'


class BacktestMetrics(BaseModel):
    total_return: float
    annual_return: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    profit_factor: float
    total_trades: int
    winning_trades: int
    losing_trades: int
    avg_win: float
    avg_loss: float
    largest_win: float
    largest_loss: float
    consecutive_wins: int
    consecutive_losses: int


class BacktestResponse(BaseModel):
    ticker: str
    strategy_name: str
    metrics: BacktestMetrics
    trades: List[Trade]
    daily_values: List[Dict[str, Any]]  # date, portfolio_value, cash, holdings
    signals: List[TradeSignal]
    equity_curve: List[Dict[str, Any]]  # date, value, cumulative_return


class StrategyComparison(BaseModel):
    comparison: List[Dict[str, Any]]
    best_strategy: str
    best_metric: str


# ==================== PORTFOLIO SCHEMAS ====================

class PortfolioAsset(BaseModel):
    ticker: str
    weight: float  # 0-1
    quantity: Optional[float] = None


class PortfolioRequest(BaseModel):
    assets: List[PortfolioAsset]
    start_date: str
    end_date: str
    rebalance_frequency: Optional[str] = None  # 'daily', 'weekly', 'monthly', None


class PortfolioMetrics(BaseModel):
    total_value: float
    daily_change: float
    daily_change_percent: float
    year_to_date_return: float
    total_return: float


# ==================== FILTER SCHEMAS ====================

class StockFilter(BaseModel):
    sectors: Optional[List[str]] = None
    indices: Optional[List[str]] = None
    market_cap_min: Optional[float] = None
    market_cap_max: Optional[float] = None
    pe_ratio_min: Optional[float] = None
    pe_ratio_max: Optional[float] = None
    dividend_yield_min: Optional[float] = None
    price_min: Optional[float] = None
    price_max: Optional[float] = None
    volume_min: Optional[int] = None
    search: Optional[str] = None  # ticker or name search

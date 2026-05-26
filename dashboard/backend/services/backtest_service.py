"""
Backtesting service for strategy evaluation.
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


class BacktestService:
    """Service for backtesting trading strategies."""

    def __init__(self):
        from dashboard.backend.services.data_service import DataService
        from dashboard.backend.services.analysis_service import AnalysisService
        
        self.data_service = DataService()
        self.analysis_service = AnalysisService()

    def run_backtest(self, request: Any) -> Dict[str, Any]:
        """Run backtest for a trading strategy."""
        try:
            ticker = request.ticker
            start_date = request.start_date
            end_date = request.end_date
            strategy_name = request.strategy_name
            strategy_params = request.strategy_params
            initial_capital = request.initial_capital
            position_size = request.position_size
            commission = request.commission

            # Get price data
            df = self.data_service.get_price_dataframe(ticker, start_date, end_date)

            if df.empty:
                raise ValueError(f"No data found for {ticker} between {start_date} and {end_date}")

            # Generate signals based on strategy
            signals = self._generate_signals(strategy_name, df, strategy_params)
            df = signals.copy()

            # Run backtest
            trades = []
            daily_values = []
            positions = {}  # Tracking open positions
            cash = initial_capital
            portfolio_value = initial_capital
            holdings = {}

            for idx, row in df.iterrows():
                date = idx.strftime("%Y-%m-%d")
                close_price = row["close"]
                signal = row.get("signal", 0)

                # Process trades
                if signal == 1 and cash > 0:  # Buy signal
                    trade_size = position_size
                    quantity = (cash * trade_size) / close_price
                    cost = quantity * close_price
                    commission_cost = cost * commission

                    holdings[ticker] = holdings.get(ticker, 0) + quantity
                    cash -= (cost + commission_cost)

                    trades.append({
                        "entry_date": date,
                        "entry_price": close_price,
                        "quantity": quantity,
                        "commission": commission_cost,
                        "status": "open",
                    })

                elif signal == -1 and holdings.get(ticker, 0) > 0:  # Sell signal
                    quantity = holdings.get(ticker, 0)
                    proceeds = quantity * close_price
                    commission_cost = proceeds * commission

                    # Close oldest trade
                    if trades and trades[-1]["status"] == "open":
                        trades[-1]["exit_date"] = date
                        trades[-1]["exit_price"] = close_price
                        trades[-1]["pnl"] = (close_price - trades[-1]["entry_price"]) * quantity - commission_cost
                        trades[-1]["pnl_percent"] = (trades[-1]["pnl"] / (trades[-1]["entry_price"] * quantity)) * 100
                        trades[-1]["status"] = "closed"

                    cash += (proceeds - commission_cost)
                    holdings[ticker] = 0

                # Calculate portfolio value
                holdings_value = sum(qty * close_price for ticker, qty in holdings.items())
                portfolio_value = cash + holdings_value

                daily_values.append({
                    "date": date,
                    "portfolio_value": portfolio_value,
                    "cash": cash,
                    "holdings_value": holdings_value,
                    "price": close_price,
                })

            # Calculate metrics
            metrics = self._calculate_metrics(
                daily_values,
                trades,
                initial_capital,
                df
            )

            return {
                "ticker": ticker,
                "strategy_name": strategy_name,
                "metrics": metrics,
                "trades": [self._trade_dict_to_response(t) for t in trades],
                "daily_values": daily_values,
                "signals": self._extract_signals(df, ticker),
                "equity_curve": self._calculate_equity_curve(daily_values),
            }
        except Exception as e:
            logger.error(f"Error running backtest: {e}")
            raise

    def optimize_parameters(
        self,
        ticker: str,
        strategy: str,
        param_ranges: Dict[str, Any]
    ) -> Dict[str, Any]:
        """Optimize strategy parameters."""
        # This would iterate through parameter combinations
        # and return best parameters based on metrics
        # Implementation would follow similar backtest logic
        raise NotImplementedError("Parameter optimization coming soon")

    def compare_strategies(
        self,
        ticker: str,
        strategies: List[Dict[str, Any]]
    ) -> Dict[str, Any]:
        """Compare multiple strategies."""
        comparisons = []
        best_strategy = None
        best_return = -float('inf')

        for strategy_config in strategies:
            # Run backtest for each strategy
            # Add results to comparisons
            pass

        return {"comparison": comparisons, "best_strategy": best_strategy}

    def _generate_signals(
        self,
        strategy_name: str,
        df: pd.DataFrame,
        params: Dict[str, Any]
    ) -> pd.DataFrame:
        """Generate trading signals based on strategy."""
        df = df.copy()
        df["signal"] = 0

        if strategy_name == "sma_crossover":
            fast_period = params.get("fast_period", 20)
            slow_period = params.get("slow_period", 50)

            df["sma_fast"] = df["close"].rolling(window=fast_period).mean()
            df["sma_slow"] = df["close"].rolling(window=slow_period).mean()

            df.loc[df["sma_fast"] > df["sma_slow"], "signal"] = 1
            df.loc[df["sma_fast"] <= df["sma_slow"], "signal"] = -1

        elif strategy_name == "rsi":
            period = params.get("period", 14)
            upper_threshold = params.get("upper_threshold", 70)
            lower_threshold = params.get("lower_threshold", 30)

            rsi = self.analysis_service._calculate_rsi(df["close"], period)
            df.loc[rsi < lower_threshold, "signal"] = 1
            df.loc[rsi > upper_threshold, "signal"] = -1

        elif strategy_name == "bollinger":
            period = params.get("period", 20)
            bb_upper, bb_middle, bb_lower = self.analysis_service._calculate_bollinger_bands(df["close"], period)

            df.loc[df["close"] < bb_lower, "signal"] = 1  # Oversold - buy
            df.loc[df["close"] > bb_upper, "signal"] = -1  # Overbought - sell

        elif strategy_name == "macd":
            macd, signal, macd_diff = self.analysis_service._calculate_macd(df["close"])
            df.loc[macd > signal, "signal"] = 1
            df.loc[macd <= signal, "signal"] = -1

        return df

    def _calculate_metrics(
        self,
        daily_values: List[Dict],
        trades: List[Dict],
        initial_capital: float,
        price_df: pd.DataFrame
    ) -> Dict[str, Any]:
        """Calculate backtest performance metrics."""
        if not daily_values:
            return {}

        final_value = daily_values[-1]["portfolio_value"]
        total_return = (final_value - initial_capital) / initial_capital
        
        # Extract returns
        returns = []
        for i in range(1, len(daily_values)):
            prev_value = daily_values[i-1]["portfolio_value"]
            curr_value = daily_values[i]["portfolio_value"]
            if prev_value > 0:
                returns.append((curr_value - prev_value) / prev_value)

        returns = np.array(returns)
        annual_return = (final_value / initial_capital) ** (252 / len(daily_values)) - 1 if len(daily_values) > 0 else 0

        # Sharpe ratio
        if len(returns) > 0 and returns.std() > 0:
            sharpe_ratio = (returns.mean() * 252) / (returns.std() * np.sqrt(252))
        else:
            sharpe_ratio = 0

        # Max drawdown
        portfolio_values = np.array([d["portfolio_value"] for d in daily_values])
        running_max = np.maximum.accumulate(portfolio_values)
        drawdown = (portfolio_values - running_max) / running_max
        max_drawdown = np.min(drawdown)

        # Trade metrics
        closed_trades = [t for t in trades if t.get("status") == "closed"]
        winning_trades = [t for t in closed_trades if t.get("pnl", 0) > 0]
        losing_trades = [t for t in closed_trades if t.get("pnl", 0) <= 0]

        win_rate = len(winning_trades) / len(closed_trades) if closed_trades else 0
        avg_win = np.mean([t["pnl"] for t in winning_trades]) if winning_trades else 0
        avg_loss = np.mean([t["pnl"] for t in losing_trades]) if losing_trades else 0
        profit_factor = abs(avg_win * len(winning_trades)) / abs(avg_loss * len(losing_trades)) if avg_loss != 0 else 0

        return {
            "total_return": float(total_return),
            "annual_return": float(annual_return),
            "sharpe_ratio": float(sharpe_ratio),
            "max_drawdown": float(max_drawdown),
            "win_rate": float(win_rate),
            "profit_factor": float(profit_factor),
            "total_trades": len(closed_trades),
            "winning_trades": len(winning_trades),
            "losing_trades": len(losing_trades),
            "avg_win": float(avg_win),
            "avg_loss": float(avg_loss),
            "largest_win": float(max([t["pnl"] for t in winning_trades], default=0)),
            "largest_loss": float(min([t["pnl"] for t in losing_trades], default=0)),
            "consecutive_wins": self._consecutive_wins(closed_trades),
            "consecutive_losses": self._consecutive_losses(closed_trades),
        }

    @staticmethod
    def _trade_dict_to_response(trade: Dict) -> Dict:
        """Convert trade dict to response format."""
        return {
            "entry_date": trade.get("entry_date"),
            "exit_date": trade.get("exit_date"),
            "entry_price": trade.get("entry_price"),
            "exit_price": trade.get("exit_price"),
            "quantity": trade.get("quantity"),
            "side": "long",
            "pnl": trade.get("pnl"),
            "pnl_percent": trade.get("pnl_percent"),
            "commission": trade.get("commission"),
            "status": trade.get("status", "open"),
        }

    @staticmethod
    def _extract_signals(df: pd.DataFrame, ticker: str) -> List[Dict]:
        """Extract trading signals from dataframe."""
        signals = []
        for idx, row in df.iterrows():
            if row.get("signal") != 0:
                signals.append({
                    "date": idx.strftime("%Y-%m-%d"),
                    "ticker": ticker,
                    "signal": "buy" if row["signal"] == 1 else "sell",
                    "price": float(row["close"]),
                })
        return signals

    @staticmethod
    def _calculate_equity_curve(daily_values: List[Dict]) -> List[Dict]:
        """Calculate equity curve."""
        if not daily_values:
            return []

        initial_value = daily_values[0]["portfolio_value"]
        equity_curve = []

        for d in daily_values:
            cumulative_return = (d["portfolio_value"] - initial_value) / initial_value
            equity_curve.append({
                "date": d["date"],
                "value": d["portfolio_value"],
                "cumulative_return": cumulative_return,
            })

        return equity_curve

    @staticmethod
    def _consecutive_wins(trades: List[Dict]) -> int:
        """Calculate longest consecutive winning trades."""
        max_wins = 0
        current_wins = 0

        for trade in trades:
            if trade.get("pnl", 0) > 0:
                current_wins += 1
                max_wins = max(max_wins, current_wins)
            else:
                current_wins = 0

        return max_wins

    @staticmethod
    def _consecutive_losses(trades: List[Dict]) -> int:
        """Calculate longest consecutive losing trades."""
        max_losses = 0
        current_losses = 0

        for trade in trades:
            if trade.get("pnl", 0) <= 0:
                current_losses += 1
                max_losses = max(max_losses, current_losses)
            else:
                current_losses = 0

        return max_losses

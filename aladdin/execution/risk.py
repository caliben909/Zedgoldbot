# risk/risk_engine.py
from datetime import datetime, date
from typing import Dict

from config.settings import (
    MAX_RISK_PER_TRADE,
    MAX_DAILY_DRAWDOWN,
    MAX_OPEN_TRADES
)


class RiskEngine:
    def __init__(
        self,
        max_risk_per_trade: float = MAX_RISK_PER_TRADE,
        max_daily_drawdown: float = MAX_DAILY_DRAWDOWN
    ):
        self.max_risk_per_trade = max_risk_per_trade
        self.max_daily_drawdown = max_daily_drawdown

        self.start_of_day_equity: float = 0.0
        self.current_equity: float = 0.0
        self.current_date: date | None = None

        self.open_trades: Dict[str, int] = {}  # instrument -> count

    # =========================
    # DAILY RESET
    # =========================

    def reset_day(self, equity: float, now: datetime):
        """
        Must be called once per trading day.
        """
        self.start_of_day_equity = equity
        self.current_equity = equity
        self.current_date = now.date()
        self.open_trades.clear()

    # =========================
    # UPDATE EQUITY
    # =========================

    def update_equity(self, new_equity: float):
        self.current_equity = new_equity

    # =========================
    # TRADE PERMISSION
    # =========================

    def allow_trade(self, instrument: str, now: datetime) -> bool:
        """
        Hard risk gate.
        """

        # New day → reset handled upstream
        if self.current_date != now.date():
            return False

        # Daily drawdown check
        dd = (self.start_of_day_equity - self.current_equity) / self.start_of_day_equity
        if dd >= self.max_daily_drawdown:
            return False

        # Max concurrent exposure
        if sum(self.open_trades.values()) >= MAX_OPEN_TRADES:
            return False

        return True

    # =========================
    # POSITION SIZING
    # =========================

    def calculate_position_size(
        self,
        instrument: str,
        entry_price: float,
        stop_price: float,
        pip_value: float = 1.0
    ) -> float:
        """
        Risk-based sizing using stop distance.
        """

        risk_amount = self.current_equity * self.max_risk_per_trade
        stop_distance = abs(entry_price - stop_price)

        if stop_distance <= 0:
            raise ValueError("Invalid stop distance")

        units = risk_amount / (stop_distance * pip_value)
        return round(units, 2)

    # =========================
    # STOP CALCULATION
    # =========================

    def calculate_stop(self, df, direction: str) -> float:
        """
        Structure-based stop.
        """
        if direction == "bullish":
            return df["low"].rolling(5).min().iloc[-1]
        else:
            return df["high"].rolling(5).max().iloc[-1]

    # =========================
    # REGISTER TRADE
    # =========================

    def register_trade(self, signal):
        self.open_trades[signal.instrument] = (
            self.open_trades.get(signal.instrument, 0) + 1
        )

    def close_trade(self, instrument: str):
        if instrument in self.open_trades:
            self.open_trades[instrument] -= 1
            if self.open_trades[instrument] <= 0:
                del self.open_trades[instrument]

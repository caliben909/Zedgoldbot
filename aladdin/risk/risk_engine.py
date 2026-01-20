# risk/risk_engine.py
from typing import Dict, Optional
import pandas as pd


# =========================
# RISK CONFIG
# =========================

MAX_RISK_PER_TRADE = 0.005        # 0.5%
MAX_TOTAL_RISK = 0.01             # 1% aggregate
MAX_CORRELATED_TRADES = 2


# =========================
# ACCOUNT STATE
# =========================

class AccountState:
    def __init__(self, balance: float):
        self.balance = balance
        self.open_trades = []

    def total_risk(self) -> float:
        return sum(t["risk_pct"] for t in self.open_trades)

    def correlated_count(self, currency: str) -> int:
        return sum(currency in t["instrument"] for t in self.open_trades)


# =========================
# STOP LOGIC
# =========================

def calculate_stop(
    df: pd.DataFrame,
    direction: str,
    buffer_pips: float = 0.0
) -> Optional[float]:
    """
    Stop goes beyond recent structure.
    """

    if direction == "bullish":
        recent_low = df["low"].tail(10).min()
        return recent_low - buffer_pips

    if direction == "bearish":
        recent_high = df["high"].tail(10).max()
        return recent_high + buffer_pips

    return None


# =========================
# POSITION SIZING
# =========================

def calculate_position_size(
    balance: float,
    entry: float,
    stop: float,
    risk_pct: float,
    pip_value: float
) -> float:
    """
    Fixed fractional position sizing.
    """

    risk_amount = balance * risk_pct
    stop_distance = abs(entry - stop)

    if stop_distance == 0:
        return 0.0

    position_size = risk_amount / (stop_distance * pip_value)
    return round(position_size, 2)


# =========================
# RISK GATES
# =========================

def allow_trade(
    account: AccountState,
    instrument: str,
    risk_pct: float
) -> bool:
    """
    Enforce max risk and correlation rules.
    """

    if risk_pct > MAX_RISK_PER_TRADE:
        return False

    if account.total_risk() + risk_pct > MAX_TOTAL_RISK:
        return False

    # USD correlation example
    if "USD" in instrument:
        if account.correlated_count("USD") >= MAX_CORRELATED_TRADES:
            return False

    return True


# =========================
# REGISTER TRADE
# =========================

def register_trade(
    account: AccountState,
    instrument: str,
    risk_pct: float,
    direction: str,
    entry: float,
    stop: float
):
    """
    Track open trades for risk management.
    """

    account.open_trades.append({
        "instrument": instrument,
        "risk_pct": risk_pct,
        "direction": direction,
        "entry": entry,
        "stop": stop
    })


# =========================
# INVALIDATION CHECK
# =========================

def trade_invalidated(
    candle: pd.Series,
    trade: Dict
) -> bool:
    """
    Exit early if structure is violated.
    """

    if trade["direction"] == "bullish":
        return candle["low"] <= trade["stop"]

    if trade["direction"] == "bearish":
        return candle["high"] >= trade["stop"]

    return False

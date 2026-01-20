# execution/entry_engine.py
from typing import Dict, Optional
import pandas as pd

from config.instruments import SESSION_FILTERS
from confirmations.smt import confirm_htf_smt, confirm_ltf_smt
from structure.cisd import detect_cisd
from liquidity.liquidity_events import LiquidityEvent
from liquidity.session_levels import SessionLevels


# =========================
# ENTRY SIGNAL STRUCTURE
# =========================

class EntrySignal:
    def __init__(
        self,
        instrument: str,
        direction: str,
        timeframe: str,
        entry_price: float,
        time
    ):
        self.instrument = instrument
        self.direction = direction
        self.timeframe = timeframe
        self.entry_price = entry_price
        self.time = time

    def as_dict(self):
        return self.__dict__


# =========================
# SESSION GATE
# =========================

def session_allowed(instrument: str, current_session: str) -> bool:
    allowed = SESSION_FILTERS.get(instrument, [])
    return current_session in allowed


# =========================
# PD ARRAY CHECK
# =========================

def price_in_pd_array(
    price: float,
    pd_array: Dict
) -> bool:
    """
    PD array defined as {'high': x, 'low': y}
    """
    return pd_array["low"] <= price <= pd_array["high"]


# =========================
# BIAS RESOLUTION
# =========================

def resolve_bias(liquidity_event: LiquidityEvent) -> Optional[str]:
    if liquidity_event.level_type == "high":
        return "bearish"
    if liquidity_event.level_type == "low":
        return "bullish"
    return None


# =========================
# ENTRY ENGINE
# =========================

def evaluate_entry(
    instrument: str,
    current_session: str,
    liquidity_event: LiquidityEvent,
    session_levels: SessionLevels,
    htf_primary: pd.DataFrame,
    htf_secondary: pd.DataFrame,
    ltf_primary: pd.DataFrame,
    ltf_secondary: pd.DataFrame,
    execution_df: pd.DataFrame,
    htf_pd_array: Dict,
    execution_tf: str
) -> Optional[EntrySignal]:
    """
    Full ALADDIN entry validation pipeline.
    """

    # --------
    # 1. Session Gate
    # --------
    if not session_allowed(instrument, current_session):
        return None

    # --------
    # 2. Liquidity Gate
    # --------
    if liquidity_event is None or liquidity_event.event_type != "sweep":
        return None

    # --------
    # 3. Bias
    # --------
    bias = resolve_bias(liquidity_event)
    if bias is None:
        return None

    # --------
    # 4. Price in HTF PD Array
    # --------
    current_price = execution_df.iloc[-1]["close"]

    if not price_in_pd_array(current_price, htf_pd_array):
        return None

    # --------
    # 5. SMT CONFIRMATION
    # --------
    if not confirm_htf_smt(htf_primary, htf_secondary, bias):
        return None

    if not confirm_ltf_smt(ltf_primary, ltf_secondary, bias):
        return None

    # --------
    # 6. CISD (EXECUTION TF)
    # --------
    cisd = detect_cisd(execution_df, liquidity_event.as_dict())
    if not cisd:
        return None

    # --------
    # 7. ENTRY CONFIRMATION CANDLE
    # --------
    last_candle = execution_df.iloc[-1]

    if bias == "bullish" and last_candle["close"] <= last_candle["open"]:
        return None

    if bias == "bearish" and last_candle["close"] >= last_candle["open"]:
        return None

    # --------
    # 8. ENTRY SIGNAL
    # --------
    return EntrySignal(
        instrument=instrument,
        direction=bias,
        timeframe=execution_tf,
        entry_price=last_candle["close"],
        time=last_candle.name
    )

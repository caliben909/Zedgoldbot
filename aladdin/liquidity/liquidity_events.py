# liquidity/liquidity_events.py
import pandas as pd
from typing import Dict, Optional


# =========================
# EVENT STRUCTURE
# =========================

class LiquidityEvent:
    def __init__(
        self,
        session: str,
        level_type: str,  # 'high' or 'low'
        level_price: float,
        event_type: str,  # 'sweep', 'break_hold'
        candle_time
    ):
        self.session = session
        self.level_type = level_type
        self.level_price = level_price
        self.event_type = event_type
        self.candle_time = candle_time

    def as_dict(self):
        return {
            "session": self.session,
            "level_type": self.level_type,
            "level_price": self.level_price,
            "event_type": self.event_type,
            "time": self.candle_time
        }


# =========================
# CORE DETECTION LOGIC
# =========================

def detect_liquidity_event(
    candle: pd.Series,
    session_levels: Dict[str, Dict]
) -> Optional[LiquidityEvent]:
    """
    Detect liquidity events against completed session levels.
    """

    high = candle["high"]
    low = candle["low"]
    close = candle["close"]
    ts = candle.name

    for session, data in session_levels.items():

        if not data.get("completed"):
            continue

        session_high = data.get("high")
        session_low = data.get("low")

        # ---------
        # HIGH SWEEP
        # ---------
        if session_high:
            if high > session_high and close < session_high:
                return LiquidityEvent(
                    session=session,
                    level_type="high",
                    level_price=session_high,
                    event_type="sweep",
                    candle_time=ts
                )

            if high > session_high and close > session_high:
                return LiquidityEvent(
                    session=session,
                    level_type="high",
                    level_price=session_high,
                    event_type="break_hold",
                    candle_time=ts
                )

        # --------
        # LOW SWEEP
        # --------
        if session_low:
            if low < session_low and close > session_low:
                return LiquidityEvent(
                    session=session,
                    level_type="low",
                    level_price=session_low,
                    event_type="sweep",
                    candle_time=ts
                )

            if low < session_low and close < session_low:
                return LiquidityEvent(
                    session=session,
                    level_type="low",
                    level_price=session_low,
                    event_type="break_hold",
                    candle_time=ts
                )

    return None


# =========================
# MULTI-CANDLE CONFIRMATION
# =========================

def confirm_rejection(
    sweep_event: LiquidityEvent,
    next_candle: pd.Series
) -> bool:
    """
    Confirm rejection after a sweep.
    """

    if sweep_event.level_type == "high":
        return next_candle["close"] < sweep_event.level_price

    if sweep_event.level_type == "low":
        return next_candle["close"] > sweep_event.level_price

    return False


# =========================
# DISPLACEMENT CHECK
# =========================

def detect_displacement(
    candles: pd.DataFrame,
    lookback: int = 3,
    min_body_ratio: float = 0.6
) -> bool:
    """
    Detect strong displacement after liquidity event.
    """

    if len(candles) < lookback:
        return False

    recent = candles.tail(lookback)

    for _, c in recent.iterrows():
        body = abs(c["close"] - c["open"])
        range_ = c["high"] - c["low"]

        if range_ == 0:
            continue

        if body / range_ >= min_body_ratio:
            return True

    return False

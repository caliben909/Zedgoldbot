# structure/cisd.py
import pandas as pd
from typing import Optional, Dict


# =========================
# SWING DETECTION
# =========================

def detect_swings(
    df: pd.DataFrame,
    lookback: int = 2
) -> pd.DataFrame:
    """
    Detect swing highs and lows using fractal logic.
    """

    df = df.copy()
    df["swing_high"] = False
    df["swing_low"] = False

    for i in range(lookback, len(df) - lookback):
        high = df.iloc[i]["high"]
        low = df.iloc[i]["low"]

        if high == max(df.iloc[i - lookback:i + lookback + 1]["high"]):
            df.iloc[i, df.columns.get_loc("swing_high")] = True

        if low == min(df.iloc[i - lookback:i + lookback + 1]["low"]):
            df.iloc[i, df.columns.get_loc("swing_low")] = True

    return df


# =========================
# STRUCTURE BREAK
# =========================

def detect_structure_break(
    df: pd.DataFrame,
    direction: str
) -> Optional[Dict]:
    """
    Detect break in market structure (BOS).
    """

    swings = detect_swings(df)

    if direction == "bearish":
        last_swing_low = swings[swings["swing_low"]].iloc[-1:]
        if not last_swing_low.empty:
            level = last_swing_low["low"].values[0]
            if df.iloc[-1]["close"] < level:
                return {
                    "type": "bearish_bos",
                    "level": level,
                    "time": df.index[-1]
                }

    if direction == "bullish":
        last_swing_high = swings[swings["swing_high"]].iloc[-1:]
        if not last_swing_high.empty:
            level = last_swing_high["high"].values[0]
            if df.iloc[-1]["close"] > level:
                return {
                    "type": "bullish_bos",
                    "level": level,
                    "time": df.index[-1]
                }

    return None


# =========================
# CISD CONFIRMATION
# =========================

def detect_cisd(
    df: pd.DataFrame,
    liquidity_event: Dict
) -> Optional[Dict]:
    """
    Confirm Change in State of Delivery after liquidity sweep.
    """

    if liquidity_event is None:
        return None

    # If highs swept -> expect bearish CISD
    if liquidity_event["level_type"] == "high":
        return detect_structure_break(df, direction="bearish")

    # If lows swept -> expect bullish CISD
    if liquidity_event["level_type"] == "low":
        return detect_structure_break(df, direction="bullish")

    return None


# =========================
# DEALING RANGE FLIP
# =========================

def detect_dealing_range_flip(
    df: pd.DataFrame,
    lookback: int = 20
) -> bool:
    """
    Detect shift from premium to discount or vice versa.
    """

    if len(df) < lookback:
        return False

    recent = df.tail(lookback)
    high = recent["high"].max()
    low = recent["low"].min()

    eq = (high + low) / 2
    close = df.iloc[-1]["close"]

    # Price reclaims EQ in opposite direction
    if close > eq and df.iloc[-2]["close"] < eq:
        return True

    if close < eq and df.iloc[-2]["close"] > eq:
        return True

    return False

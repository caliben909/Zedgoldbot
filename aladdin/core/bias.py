# core/bias.py
from dataclasses import dataclass
from datetime import datetime
import pandas as pd

from config.settings import BIAS_TIMEFRAME, HTF_GATE_HOUR_UTC


# =========================
# DATA STRUCTURES
# =========================

@dataclass
class BiasState:
    direction: str        # "bullish", "bearish", "neutral"
    high: float
    low: float
    equilibrium: float
    timestamp: datetime


# =========================
# BIAS ENGINE
# =========================

class BiasEngine:
    def __init__(self):
        self.current_bias: BiasState | None = None
        self.last_gate_date: datetime | None = None

    # -------------------------
    # TIME GATE
    # -------------------------

    def _gate_open(self, now: datetime) -> bool:
        """
        Bias can only be set AFTER the 10am NY 4H candle opens.
        """
        return now.hour >= HTF_GATE_HOUR_UTC

    # -------------------------
    # PD ARRAYS (HTF)
    # -------------------------

    def _get_pd_arrays(self, df_4h: pd.DataFrame) -> tuple[float, float, float]:
        """
        Use the PREVIOUS completed 4H candle.
        """
        prev = df_4h.iloc[-2]

        high = prev["high"]
        low = prev["low"]
        eq = (high + low) / 2

        return high, low, eq

    # -------------------------
    # BIAS CALCULATION
    # -------------------------

    def calculate_bias(
        self,
        df_4h: pd.DataFrame,
        now: datetime
    ) -> BiasState | None:
        """
        Returns BiasState or None if gate not open.
        """

        if not self._gate_open(now):
            return None

        # Prevent re-calculating bias multiple times per day
        if self.last_gate_date and self.last_gate_date.date() == now.date():
            return self.current_bias

        if len(df_4h) < 3:
            return None

        high, low, eq = self._get_pd_arrays(df_4h)
        current_price = df_4h.iloc[-1]["close"]

        if current_price > eq:
            direction = "bullish"
        elif current_price < eq:
            direction = "bearish"
        else:
            direction = "neutral"

        self.current_bias = BiasState(
            direction=direction,
            high=high,
            low=low,
            equilibrium=eq,
            timestamp=now
        )

        self.last_gate_date = now
        return self.current_bias

    # -------------------------
    # VALIDATION
    # -------------------------

    def is_aligned(self, trade_direction: str) -> bool:
        """
        Ensure LTF trade aligns with HTF bias.
        """
        if not self.current_bias:
            return False

        return trade_direction == self.current_bias.direction

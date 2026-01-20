# liquidity/session_levels.py
import pandas as pd
from datetime import datetime, date
from typing import Dict

from config.sessions import SESSIONS


# =========================
# SESSION LEVEL CONTAINER
# =========================

class SessionLevels:
    """
    Tracks rolling high/low for each session.
    """

    def __init__(self):
        self.levels: Dict[str, Dict] = {}
        self.current_session_date = None

        for session in SESSIONS:
            self.levels[session] = {
                "high": None,
                "low": None,
                "date": None,
                "completed": False
            }

    # =========================
    # RESET LOGIC
    # =========================

    def reset_session(self, session: str, session_date: date):
        self.levels[session] = {
            "high": None,
            "low": None,
            "date": session_date,
            "completed": False
        }

    # =========================
    # UPDATE LOGIC
    # =========================

    def update(self, candle: pd.Series):
        """
        Update session levels using a single candle.
        Candle must include: high, low, session
        """

        session = candle["session"]
        ts = candle.name
        candle_date = ts.date()

        if session not in SESSIONS:
            return

        session_data = self.levels[session]

        # First candle of session (reset)
        if session_data["date"] != candle_date:
            self.reset_session(session, candle_date)

        # Update high/low
        high = candle["high"]
        low = candle["low"]

        if session_data["high"] is None or high > session_data["high"]:
            session_data["high"] = high

        if session_data["low"] is None or low < session_data["low"]:
            session_data["low"] = low

    # =========================
    # CLOSE SESSION
    # =========================

    def mark_session_complete(self, session: str):
        """
        Lock session levels once the session ends.
        """
        if session in self.levels:
            self.levels[session]["completed"] = True

    # =========================
    # ACCESSORS
    # =========================

    def get_high(self, session: str):
        return self.levels.get(session, {}).get("high")

    def get_low(self, session: str):
        return self.levels.get(session, {}).get("low")

    def is_completed(self, session: str) -> bool:
        return self.levels.get(session, {}).get("completed", False)

    def snapshot(self) -> Dict:
        """
        Return a copy of all session levels.
        """
        return {k: v.copy() for k, v in self.levels.items()}


# =========================
# BATCH BUILDER (BACKTEST)
# =========================

def build_session_levels(df: pd.DataFrame) -> Dict[str, Dict]:
    """
    Build session levels from historical data.
    Used for backtesting and validation.
    """

    levels = {}

    for session in SESSIONS:
        session_df = df[df["session"] == session]

        if session_df.empty:
            continue

        levels[session] = {
            "high": session_df["high"].max(),
            "low": session_df["low"].min(),
            "date": session_df.index[-1].date(),
            "completed": True
        }

    return levels

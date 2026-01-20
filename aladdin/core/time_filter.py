# core/time_filter.py
from datetime import datetime, timedelta
from typing import Optional

from config.settings import HTF_GATE_HOUR_UTC


# =========================
# TIME GATE ENGINE
# =========================

class TimeGate:
    """
    Enforces the 10am NY 4H candle gate.
    Gate opens ONCE per trading day.
    """

    def __init__(self):
        self.last_open_date: Optional[datetime.date] = None

    # -------------------------
    # CHECK GATE
    # -------------------------

    def is_open(self, now: datetime) -> bool:
        """
        Returns True only once per day,
        at or after the 10am NY 4H candle open.
        """

        # Weekend protection
        if now.weekday() >= 5:
            return False

        # Before gate hour → closed
        if now.hour < HTF_GATE_HOUR_UTC:
            return False

        # Already opened today → closed
        if self.last_open_date == now.date():
            return False

        # Gate opens
        self.last_open_date = now.date()
        return True

    # -------------------------
    # FORCE RESET (OPTIONAL)
    # -------------------------

    def reset(self):
        """
        Manual reset (used in backtests or replays).
        """
        self.last_open_date = None

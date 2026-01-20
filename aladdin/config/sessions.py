# config/sessions.py
from datetime import time

"""
SESSION DEFINITIONS (UTC)
------------------------
These are INTENTIONAL, not retail timezones.
They align with:
- Asia accumulation
- London manipulation
- New York expansion
"""

SESSIONS = {

    # -------------------------
    # ASIA (ACCUMULATION)
    # -------------------------
    "asia": {
        "start": time(0, 0),   # 00:00 UTC
        "end": time(5, 0)      # 05:00 UTC
    },

    # -------------------------
    # LONDON (MANIPULATION)
    # -------------------------
    "london": {
        "start": time(7, 0),   # 07:00 UTC
        "end": time(10, 0)     # 10:00 UTC
    },

    # -------------------------
    # NEW YORK (EXPANSION)
    # -------------------------
    "new_york": {
        "start": time(13, 0),  # 13:00 UTC
        "end": time(16, 0)     # 16:00 UTC
    }
}

# =========================
# TRADING HOURS
# =========================

TRADING_HOURS = {
    "forex": {
        "start": time(0, 0),
        "end": time(23, 59)
    }
}

# =========================
# HARD TRADE GATES
# =========================

# ALADDIN RULE:
# No trades before the 10:00 London 4H candle opens
TRADE_START_TIME = time(10, 0)

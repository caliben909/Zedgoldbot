"""
INSTRUMENT UNIVERSE + SMT & EXECUTION CONFIG
-------------------------------------------
This file defines:
1. Tradable instruments
2. Correlated SMT instruments
3. HTF -> LTF execution mapping
4. Asset class grouping (FX vs Metals)
"""

# =========================
# TRADABLE INSTRUMENTS
# =========================

INSTRUMENTS = [
    "XAUUSD",
    "EURUSD",
    "GBPUSD",
    "AUDUSD",
    "NZDUSD",
    "USDJPY",
    "USDCHF",
    "USDCAD",
]

FX_PAIRS = [
    "EURUSD",
    "GBPUSD",
    "AUDUSD",
    "NZDUSD",
    "USDJPY",
    "USDCHF",
    "USDCAD",
]

METALS = ["XAUUSD"]

# =========================
# SMT (SMART MONEY TOOL) MAPPINGS
# =========================
# Rule:
# - SMT must occur on SAME timeframe as liquidity sweep
# - FX uses correlated FX pairs
# - Gold uses intermarket confirmation (USD proxy)

SMT_MAPPINGS = {

    # -------- FX MAJORS --------
    "EURUSD": {
        "correlated": "GBPUSD",
        "timeframe": "5m"
    },

    "GBPUSD": {
        "correlated": "EURUSD",
        "timeframe": "5m"
    },

    "AUDUSD": {
        "correlated": "NZDUSD",
        "timeframe": "5m"
    },

    "NZDUSD": {
        "correlated": "AUDUSD",
        "timeframe": "5m"
    },

    # JPY complex
    "USDJPY": {
        "correlated": "EURJPY",
        "timeframe": "5m"
    },

    # CHF complex
    "USDCHF": {
        "correlated": "EURCHF",
        "timeframe": "5m"
    },

    # CAD complex
    "USDCAD": {
        "correlated": "WTICO",  # crude proxy (optional / advanced)
        "timeframe": "5m"
    },

    # -------- METALS --------
    "XAUUSD": {
        "correlated": "DXY",    # USD strength proxy
        "timeframe": "5m"
    }
}

# =========================
# HTF → LTF EXECUTION MAP
# =========================
# This is NON-NEGOTIABLE and enforces alignment

EXECUTION_TIMEFRAMES = {
    "15m": "1m",
    "1h": "5m",
    "4h": "15m"
}

# =========================
# SESSION ELIGIBILITY
# =========================
# Some instruments behave poorly in certain sessions

SESSION_FILTERS = {
    "XAUUSD": ["London", "NewYork"],
    "USDJPY": ["London", "NewYork"],
    "AUDUSD": ["Asia", "London"],
    "NZDUSD": ["Asia", "London"],
    "EURUSD": ["London", "NewYork"],
    "GBPUSD": ["London", "NewYork"],
    "USDCHF": ["London", "NewYork"],
    "USDCAD": ["NewYork"]
}

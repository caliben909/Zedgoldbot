# data/feed.py
import pandas as pd
from datetime import datetime
import pytz

from oandapyV20 import API
from oandapyV20.endpoints.instruments import InstrumentsCandles

from config.settings import TIMEZONE
from config.sessions import SESSIONS


# =========================
# OANDA CLIENT
# =========================

def get_oanda_client(api_key: str, environment: str = "practice"):
    return API(access_token=api_key, environment=environment)


# =========================
# TIMEFRAME MAP
# =========================

OANDA_GRANULARITY = {
    "1m": "M1",
    "5m": "M5",
    "15m": "M15",
    "1h": "H1",
    "4h": "H4",
    "1d": "D"
}


# =========================
# FETCH CANDLES
# =========================

def fetch_candles(
    client: API,
    instrument: str,
    timeframe: str,
    count: int = 500
) -> pd.DataFrame:
    """
    Fetch OHLCV candles from OANDA and return as a DataFrame.
    """

    if timeframe not in OANDA_GRANULARITY:
        raise ValueError(f"Unsupported timeframe: {timeframe}")

    params = {
        "granularity": OANDA_GRANULARITY[timeframe],
        "count": count,
        "price": "M"
    }

    request = InstrumentsCandles(
        instrument=instrument,
        params=params
    )

    client.request(request)

    candles = request.response.get("candles", [])

    records = []
    for c in candles:
        if not c["complete"]:
            continue

        records.append({
            "time": pd.to_datetime(c["time"]),
            "open": float(c["mid"]["o"]),
            "high": float(c["mid"]["h"]),
            "low": float(c["mid"]["l"]),
            "close": float(c["mid"]["c"]),
            "volume": int(c["volume"])
        })

    df = pd.DataFrame(records)
    df.set_index("time", inplace=True)

    # Normalize to UTC
    df.index = df.index.tz_convert(pytz.UTC)

    return df


# =========================
# SESSION FILTERING
# =========================

def filter_by_session(
    df: pd.DataFrame,
    session_name: str
) -> pd.DataFrame:
    """
    Return candles only within a given session.
    """

    if session_name not in SESSIONS:
        raise ValueError(f"Unknown session: {session_name}")

    start = SESSIONS[session_name]["start"]
    end = SESSIONS[session_name]["end"]

    return df.between_time(start, end)


# =========================
# SESSION TAGGING
# =========================

def tag_sessions(df: pd.DataFrame) -> pd.DataFrame:
    """
    Add a 'session' column to each candle.
    """

    def resolve_session(ts):
        t = ts.time()
        for name, s in SESSIONS.items():
            if s["start"] <= t < s["end"]:
                return name
        return "off_session"

    df = df.copy()
    df["session"] = df.index.map(resolve_session)
    return df


# =========================
# MULTI-TF LOADER (CORE)
# =========================

def load_market_data(
    client: API,
    instrument: str,
    timeframes: list[str],
    count: int = 500
) -> dict:
    """
    Load multiple timeframes for one instrument.
    Returns a dict: { timeframe: DataFrame }
    """

    data = {}

    for tf in timeframes:
        df = fetch_candles(
            client=client,
            instrument=instrument,
            timeframe=tf,
            count=count
        )

        df = tag_sessions(df)
        data[tf] = df

    return data


# =========================
# SAFETY CHECKS
# =========================

def validate_data(df: pd.DataFrame):
    """
    Ensure data integrity.
    """

    required_cols = {"open", "high", "low", "close"}
    if not required_cols.issubset(df.columns):
        raise ValueError("OHLC data missing columns")

    if df.isnull().any().any():
        raise ValueError("NaN values detected in price data")

    if not df.index.is_monotonic_increasing:
        df.sort_index(inplace=True)

    return df

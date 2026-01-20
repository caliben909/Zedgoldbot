# config/settings.py
from os import getenv
from dotenv import load_dotenv
from datetime import time
import os
import boto3
from botocore.exceptions import NoCredentialsError

load_dotenv()

# =========================
# SECRET MANAGEMENT
# =========================

def get_secret(secret_name: str):
    """
    Fetch secret from AWS Secrets Manager
    fallback to environment variable.
    """
    try:
        client = boto3.client("secretsmanager")
        response = client.get_secret_value(SecretId=secret_name)
        return response["SecretString"]
    except Exception:
        return os.getenv(secret_name.upper().replace("-", "_"))


# =========================
# BROKER CONFIG (OANDA)
# =========================

OANDA_API_KEY = get_secret("oanda-api-key")
OANDA_ACCOUNT_ID = get_secret("oanda-account-id")
PAPER_TRADING = getenv("PAPER_TRADING", "true").lower() == "true"

if not OANDA_API_KEY or not OANDA_ACCOUNT_ID:
    raise ValueError("OANDA credentials not set")


# =========================
# RISK PARAMETERS (GLOBAL)
# =========================

MAX_RISK_PER_TRADE = float(getenv("MAX_RISK_PER_TRADE", "0.005"))  # 0.5%
MAX_DAILY_DRAWDOWN = float(getenv("MAX_DAILY_DRAWDOWN", "0.02"))   # 2%
MAX_OPEN_TRADES = int(getenv("MAX_OPEN_TRADES", "3"))

if not (0 < MAX_RISK_PER_TRADE <= 0.02):
    raise ValueError("MAX_RISK_PER_TRADE out of bounds")

if not (0 < MAX_DAILY_DRAWDOWN <= 0.05):
    raise ValueError("MAX_DAILY_DRAWDOWN out of bounds")


# =========================
# TIME & SESSION RULES
# =========================

# Higher timeframe bias
BIAS_TIMEFRAME = "H4"

# NY 10:00am 4H candle gate (UTC-adjusted)
HTF_GATE_HOUR_UTC = int(getenv("HTF_GATE_HOUR_UTC", "14"))  # 10am NY ≈ 14 UTC

# Allowed execution windows
EXECUTION_WINDOWS = {
    "asia": {
        "start": time(0, 0),
        "end": time(9, 0),
        "allowed_pairs": ["AUDUSD", "NZDUSD"]
    },
    "london": {
        "start": time(7, 0),
        "end": time(16, 0),
        "allowed_pairs": [
            "XAUUSD", "EURUSD", "GBPUSD",
            "USDJPY", "USDCHF"
        ]
    },
    "new_york": {
        "start": time(13, 30),
        "end": time(20, 0),
        "allowed_pairs": [
            "XAUUSD", "EURUSD", "GBPUSD",
            "USDJPY", "USDCAD", "USDCHF"
        ]
    }
}


# =========================
# STRATEGY CONSTRAINTS
# =========================

REQUIRE_LIQUIDITY_SWEEP = True
REQUIRE_SMT_CONFIRMATION = True
REQUIRE_CISD = True

MAX_TRADES_PER_SESSION = int(getenv("MAX_TRADES_PER_SESSION", "1"))


# =========================
# ALERTING
# =========================

TELEGRAM_BOT_TOKEN = get_secret("telegram-bot-token")
TELEGRAM_CHAT_ID = get_secret("telegram-chat-id")

if not TELEGRAM_BOT_TOKEN:
    raise ValueError("TELEGRAM_BOT_TOKEN not set")


# =========================
# LOGGING / DEBUG
# =========================

DEBUG = getenv("DEBUG", "false").lower() == "true"
LOG_LEVEL = getenv("LOG_LEVEL", "INFO")

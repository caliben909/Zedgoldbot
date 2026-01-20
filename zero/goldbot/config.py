# config.py
from os import getenv
from dotenv import load_dotenv
load_dotenv()
ACCOUNT     = int(getenv("MT4_ACCOUNT"))
PASSWORD    = getenv("MT4_PASSWORD")
SERVER      = getenv("MT4_SERVER")
RISK        = float(getenv("RISK_PER_TRADE"))
LEV         = int(getenv("LEVERAGE"))
SL_PIPS     = int(getenv("SL_PIPS"))
TP_PIPS     = int(getenv("TP_PIPS"))
MAGIC       = int(getenv("MAGIC"))
KILL_WIN    = tuple(getenv("KILL_WINDOW").split("-"))
ACCUM_WIN   = tuple(getenv("ACCUM_WINDOW").split("-"))
MIN_SCORE   = int(getenv("MIN_SWEEP_SCORE"))
MAX_DD      = float(getenv("MAX_DAILY_DD"))
SYMBOLS     = ["XAUUSD","AUDUSD","EURUSD","USDCHF","USDJPY"]
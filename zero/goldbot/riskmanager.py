# src/risk_manager.py
import pandas as pd
def rolling_max_dd(window=5):
    df = pd.read_csv("logs/trades.csv")
    equity = (df["pnl"].cumsum() + 10000).iloc[-window:]
    return equity.max() - equity.iloc[-1]
def can_trade():
    return rolling_max_dd() < config.MAX_DD
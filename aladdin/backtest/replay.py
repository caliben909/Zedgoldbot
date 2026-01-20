# backtest/replay.py - State replay engine
import pandas as pd
from execution.risk import RiskManager
from execution.broker import Broker

def replay_trades(historical_data, strategy_func, initial_balance=10000):
    """
    Replay trades on historical data.
    """
    risk_manager = RiskManager()
    broker = Broker()  # Mock for backtest
    trades = []
    balance = initial_balance

    for i, row in historical_data.iterrows():
        signal = strategy_func(row)
        if signal and risk_manager.allow_trade():
            # Simulate trade
            lot_size = risk_manager.calculate_lot_size()
            pnl = simulate_trade(row, signal, lot_size)
            balance += pnl
            risk_manager.update_drawdown(pnl)
            trades.append({'timestamp': row['time'], 'pnl': pnl, 'balance': balance})

    return pd.DataFrame(trades)

def simulate_trade(row, signal, lot_size):
    """
    Mock trade simulation.
    """
    # Simple: assume entry at close, exit after 10 pips or something
    entry = row['close']
    if signal == 'buy':
        exit_price = entry + 0.001  # 10 pips
    else:
        exit_price = entry - 0.001
    return (exit_price - entry) * lot_size * 100000  # Rough calculation
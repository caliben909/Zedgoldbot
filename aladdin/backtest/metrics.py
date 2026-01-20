# backtest/metrics.py - Stats, DD, expectancy
import numpy as np

def calculate_metrics(trades_df):
    """
    Calculate key trading metrics.
    """
    if trades_df.empty:
        return {}

    pnl = trades_df['pnl']
    balance = trades_df['balance']

    total_return = balance.iloc[-1] - balance.iloc[0]
    num_trades = len(pnl)
    win_rate = (pnl > 0).sum() / num_trades
    avg_win = pnl[pnl > 0].mean()
    avg_loss = pnl[pnl < 0].mean()
    expectancy = win_rate * avg_win + (1 - win_rate) * avg_loss

    # Sharpe Ratio (assuming daily returns)
    returns = pnl / balance.shift(1)
    sharpe = returns.mean() / returns.std() * np.sqrt(252) if returns.std() > 0 else 0

    # Max Drawdown
    peak = balance.expanding().max()
    dd = (balance - peak) / peak
    max_dd = dd.min()

    return {
        'total_return': total_return,
        'num_trades': num_trades,
        'win_rate': win_rate,
        'avg_win': avg_win,
        'avg_loss': avg_loss,
        'expectancy': expectancy,
        'sharpe_ratio': sharpe,
        'max_drawdown': max_dd
    }
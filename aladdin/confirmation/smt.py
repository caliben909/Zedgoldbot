# confirmation/smt.py - SMT divergence engine
import pandas as pd

def smt_divergence(price_data, oscillator_data, oscillator_type='rsi'):
    """
    Detect SMT (Smart Money Tool) divergence.
    Bullish: Price makes lower low, oscillator makes higher low.
    Bearish: Price makes higher high, oscillator makes lower high.
    """
    divergences = []
    for i in range(2, len(price_data)):
        # Find swing lows/highs
        if price_data[i-1]['low'] < price_data[i-2]['low'] and price_data[i-1]['low'] < price_data[i]['low']:
            # Lower low in price
            if oscillator_data[i-1] > oscillator_data[i-2]:
                divergences.append({
                    'type': 'bullish',
                    'level': price_data[i-1]['low'],
                    'timestamp': price_data[i-1]['time']
                })
        elif price_data[i-1]['high'] > price_data[i-2]['high'] and price_data[i-1]['high'] > price_data[i]['high']:
            # Higher high in price
            if oscillator_data[i-1] < oscillator_data[i-2]:
                divergences.append({
                    'type': 'bearish',
                    'level': price_data[i-1]['high'],
                    'timestamp': price_data[i-1]['time']
                })
    return divergences

def calculate_rsi(data, period=14):
    """
    Calculate RSI for SMT.
    """
    delta = pd.Series(data).diff()
    gain = (delta.where(delta > 0, 0)).rolling(window=period).mean()
    loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
    rs = gain / loss
    return 100 - (100 / (1 + rs))

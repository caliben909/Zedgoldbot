# pdarrays/fvg.py - Fair Value Gaps
def detect_fvg(data):
    """
    Detect Fair Value Gaps (FVG) in price data.
    FVG occurs when there's a gap between candles, indicating imbalance.
    """
    gaps = []
    for i in range(1, len(data) - 1):
        # Bullish FVG: Current high < previous low and current high < next low
        if data[i]['high'] < data[i-1]['low'] and data[i]['high'] < data[i+1]['low']:
            gaps.append({
                'type': 'bullish',
                'level': data[i]['high'],
                'timestamp': data[i]['time']
            })
        # Bearish FVG: Current low > previous high and current low > next high
        elif data[i]['low'] > data[i-1]['high'] and data[i]['low'] > data[i+1]['high']:
            gaps.append({
                'type': 'bearish',
                'level': data[i]['low'],
                'timestamp': data[i]['time']
            })
    return gaps

def asia_sweep(price, asia_high, asia_low, bias):
    if bias == "BULLISH":
        return price.low < asia_low and price.close > asia_low
    if bias == "BEARISH":
        return price.high > asia_high and price.close < asia_high

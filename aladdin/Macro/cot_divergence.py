import numpy as np

class COTDivergence:
    def __init__(self, cot_df, price_df):
        self.cot = cot_df
        self.price = price_df

    def detect(self, lookback=26):
        # Weekly price & COT alignment
        price_trend = self.price["close"].iloc[-1] - self.price["close"].iloc[-lookback]
        cot_trend = self.cot["net"].iloc[-1] - self.cot["net"].iloc[-lookback]

        # Bearish divergence
        if price_trend > 0 and cot_trend <= 0:
            return "BEARISH"

        # Bullish divergence
        if price_trend < 0 and cot_trend >= 0:
            return "BULLISH"

        return None

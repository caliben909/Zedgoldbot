class GapContinuation:
    def __init__(self, gap_engine):
        self.gap = gap_engine

    def asia_acceptance(self, asia_high, asia_low):
        gap_mid = (self.gap.gap_open + self.gap.friday_close) / 2

        # If Asia retraces more than 50% → no continuation
        if asia_low <= gap_mid <= asia_high:
            return False
        return True

    def london_confirmation(self, candles, atr):
        last = candles[-1]
        body = abs(last.close - last.open)

        return body >= 1.2 * atr

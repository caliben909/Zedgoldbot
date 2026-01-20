from datetime import time

LONDON_OPEN = time(8, 0)


class GapEngine:
    def __init__(self):
        self.friday_close = None
        self.gap_open = None
        self.active = False
        self.filled = False

    def register_friday_close(self, price):
        self.friday_close = price

    def detect_gap(self, monday_open, atr):
        gap = abs(monday_open - self.friday_close)
        if gap < 0.25 * atr:
            self.active = False
            return False

        self.gap_open = monday_open
        self.active = True
        return True

    def invalidate_if_trend_gap(self, htf_bias, gap_direction):
        if htf_bias == gap_direction:
            self.active = False

    def failure_detected(self, candles):
        last = candles[-1]
        prev = candles[-2]

        if self.gap_open > self.friday_close:
            return last.close < prev.low
        else:
            return last.close > prev.high

    def gap_filled(self, price):
        if not self.active:
            return False
        if self.friday_close <= price <= self.gap_open or \
           self.gap_open <= price <= self.friday_close:
            self.filled = True
            self.active = False
            return True
        return False

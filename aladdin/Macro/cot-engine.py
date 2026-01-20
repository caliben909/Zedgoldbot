import pandas as pd
from pathlib import Path

COT_LOOKBACK_YEARS = 3
EXTREME_HIGH = 0.8
EXTREME_LOW = 0.2


class COTEngine:
    def __init__(self, symbol):
        self.symbol = symbol
        self.data = self._load_cot()

    def _load_cot(self):
        path = Path(f"data/cot/{self.symbol}.csv")
        if not path.exists():
            raise FileNotFoundError(f"COT data missing for {self.symbol}")
        return pd.read_csv(path)

    def _normalize(self, net):
        recent = self.data.tail(COT_LOOKBACK_YEARS * 52)
        min_v = recent["net"].min()
        max_v = recent["net"].max()
        return (net - min_v) / (max_v - min_v)

    def get_state(self):
        latest = self.data.iloc[-1]
        net = latest["long"] - latest["short"]
        idx = self._normalize(net)

        if idx >= EXTREME_HIGH:
            return "EXTREME_LONG"
        if idx <= EXTREME_LOW:
            return "EXTREME_SHORT"
        if idx > 0.5:
            return "NET_LONG"
        return "NET_SHORT"

    def allows(self, direction):
        state = self.get_state()
        if state == "EXTREME_LONG" and direction == "BUY":
            return False
        if state == "EXTREME_SHORT" and direction == "SELL":
            return False
        if state == "NET_LONG" and direction == "SELL":
            return False
        if state == "NET_SHORT" and direction == "BUY":
            return False
        return True

import pandas as pd
from oandapyV20 import API
from oandapyV20.endpoints.instruments import InstrumentsCandles
from config import OANDA_API_KEY, ENVIRONMENT

client = API(access_token=OANDA_API_KEY, environment=ENVIRONMENT)

def get_daily_prices(instrument, count=300):
    params = {
        "count": count,
        "granularity": "D",
        "price": "M"
    }
    r = InstrumentsCandles(instrument=instrument, params=params)
    client.request(r)

    closes = [
        float(c["mid"]["c"])
        for c in r.response["candles"]
        if c["complete"]
    ]

    return pd.Series(closes)

# execution/order_manager_mt5.py
import MetaTrader5 as mt5
from datetime import datetime
from typing import Optional

from execution.entry_engine import EntrySignal
from execution.mt5_connector import MT5Connector
from config.settings import PAPER_TRADING


class MT5OrderManager:
    def __init__(self, connector: MT5Connector):
        self.connector = connector
        if not self.connector.connected:
            raise RuntimeError("MT5 not connected")

    def place_order(
        self,
        signal: EntrySignal,
        volume: float,
        stop_price: float,
        take_profit: Optional[float] = None
    ):
        self.connector.ensure_symbol(signal.instrument)

        symbol_info = mt5.symbol_info(signal.instrument)
        tick = mt5.symbol_info_tick(signal.instrument)

        order_type = (
            mt5.ORDER_TYPE_BUY
            if signal.direction == "bullish"
            else mt5.ORDER_TYPE_SELL
        )

        price = tick.ask if order_type == mt5.ORDER_TYPE_BUY else tick.bid

        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": signal.instrument,
            "volume": volume,
            "type": order_type,
            "price": price,
            "sl": stop_price,
            "tp": take_profit or 0.0,
            "deviation": 20,
            "magic": 202501,  # system ID
            "comment": "ALADDIN_EXECUTION",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }

        if PAPER_TRADING:
            print("[PAPER MT5 ORDER]")
            print(request)
            return {"status": "paper", "time": datetime.utcnow()}

        result = mt5.order_send(request)

        if result.retcode != mt5.TRADE_RETCODE_DONE:
            raise RuntimeError(f"MT5 order failed: {result.retcode}")

        return result

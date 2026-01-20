# execution/broker.py - OANDA / execution wrapper
import MetaTrader5 as mt5
from tenacity import retry, stop_after_attempt, wait_exponential
from config.settings import ACCOUNT, PASSWORD, SERVER, MAGIC, SL_PIPS, TP_PIPS

class Broker:
    def __init__(self):
        if not mt5.initialize(login=ACCOUNT, password=PASSWORD, server=SERVER):
            raise Exception(f"MT5 init failed: {mt5.last_error()}")
        print("🔥 MT4/5 API initialized")

    @retry(stop=stop_after_attempt(3), wait=wait_exponential(multiplier=1, min=4, max=10))
    def place_order(self, symbol, side, lot_size, price=None, sl_pips=SL_PIPS, tp_pips=TP_PIPS):
        order_type = mt5.ORDER_TYPE_BUY if side == 'buy' else mt5.ORDER_TYPE_SELL
        tick = mt5.symbol_info_tick(symbol)
        if not tick:
            raise Exception(f"No tick data for {symbol}")
        price = price or (tick.ask if side == 'buy' else tick.bid)
        request = {
            "action": mt5.TRADE_ACTION_DEAL,
            "symbol": symbol,
            "volume": lot_size,
            "type": order_type,
            "price": price,
            "sl": price - sl_pips * 0.1 if side == 'buy' else price + sl_pips * 0.1,
            "tp": price + tp_pips * 0.1 if side == 'buy' else price - tp_pips * 0.1,
            "deviation": 10,
            "magic": MAGIC,
            "comment": "aladdin_goldbot",
            "type_time": mt5.ORDER_TIME_GTC,
            "type_filling": mt5.ORDER_FILLING_IOC,
        }
        if tick.spread > 15:
            raise Exception("Spread too wide")
        if abs(request["price"] - tick.ask) > 3:
            raise Exception("Slippage reject")
        result = mt5.order_send(request)
        print(f"🪓 ORDER: {result}")
        return result.retcode == mt5.TRADE_RETCODE_DONE

    def get_positions(self):
        positions = mt5.positions_get()
        return [pos._asdict() for pos in positions] if positions else []
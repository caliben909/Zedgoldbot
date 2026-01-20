import MetaTrader5 as mt5
from config.settings import ACCOUNT, PASSWORD, SERVER

class MT5Connector:
    def __init__(self):
        if not mt5.initialize(login=ACCOUNT, password=PASSWORD, server=SERVER):
            raise RuntimeError("MT5 initialization failed")

    def shutdown(self):
        mt5.shutdown()

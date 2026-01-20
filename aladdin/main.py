# main.py
import time
from datetime import datetime

from config.instruments import INSTRUMENTS
from config.sessions import SESSIONS

from data.feed import MarketDataFeed
from liquidity.session_levels import SessionLevels
from liquidity.liquidity_events import LiquidityTracker
from structure.cisd import CISDDetector
from confirmations.smt import SMTDetector
from execution.entry_engine import evaluate_entry
from risk.risk_engine import RiskEngine
from execution.order_manager import OrderManager
from visualization.session_dashboard import plot_session_dashboard

from oandapyV20 import API
from config.settings import OANDA_API_KEY, OANDA_ACCOUNT_ID, PAPER_TRADING


# =========================
# SYSTEM BOOT
# =========================

api = API(access_token=OANDA_API_KEY)
data_feed = MarketDataFeed(api)

risk_engine = RiskEngine(
    max_risk_per_trade=0.005,
    max_daily_drawdown=0.02
)

order_manager = OrderManager(
    api=api,
    account_id=OANDA_ACCOUNT_ID,
    paper=PAPER_TRADING
)


# =========================
# PER-INSTRUMENT STATE
# =========================

session_levels = {i: SessionLevels() for i in INSTRUMENTS}
liquidity_trackers = {i: LiquidityTracker() for i in INSTRUMENTS}
cisd_detectors = {i: CISDDetector() for i in INSTRUMENTS}
smt_detectors = {i: SMTDetector(i) for i in INSTRUMENTS}


# =========================
# MAIN LOOP
# =========================

def run():
    print("🟢 ALADDIN SYSTEM LIVE")

    while True:
        now = datetime.utcnow()

        for instrument in INSTRUMENTS:

            # --------
            # DATA
            # --------
            df_1m = data_feed.get_candles(instrument, "M1", 500)
            df_15m = data_feed.get_candles(instrument, "M15", 300)

            if df_1m is None or df_15m is None:
                continue

            # --------
            # SESSION LOGIC
            # --------
            session_levels[instrument].update(df_1m)
            liquidity_trackers[instrument].update(
                df_1m,
                session_levels[instrument].levels
            )

            # --------
            # STRUCTURE
            # --------
            cisd = cisd_detectors[instrument].detect(df_1m)

            # --------
            # CONFIRMATIONS
            # --------
            smt = smt_detectors[instrument].check(df_15m)

            # --------
            # ENTRY
            # --------
            signal = evaluate_entry(
                df_exec=df_1m,
                liquidity_events=liquidity_trackers[instrument].events,
                cisd_event=cisd,
                smt=smt,
                instrument=instrument
            )

            if not signal:
                continue

            # --------
            # RISK
            # --------
            if not risk_engine.allow_trade(instrument, signal.time):
                continue

            stop_price = risk_engine.calculate_stop(
                df_1m,
                signal.direction
            )

            units = risk_engine.calculate_position_size(
                instrument,
                entry_price=signal.price,
                stop_price=stop_price
            )

            # --------
            # EXECUTION
            # --------
            order_manager.place_order(
                signal=signal,
                units=units,
                stop_price=stop_price
            )

            risk_engine.register_trade(signal)

            # --------
            # VISUALIZATION (OPTIONAL LIVE VIEW)
            # --------
            plot_session_dashboard(
                df=df_1m,
                session_levels=session_levels[instrument].levels,
                liquidity_events=liquidity_trackers[instrument].events,
                cisd_events=[cisd] if cisd else None,
                trades=[signal.as_dict()],
                instrument=instrument
            )

        time.sleep(60)  # 1-minute heartbeat


# =========================
# ENTRY POINT
# =========================

if __name__ == "__main__":
    run()

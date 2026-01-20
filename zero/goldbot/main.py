# src/main.py
from flask import Flask, request
from src.session import is_kill_window, news_block
from src.sweep import sweep_score
from src.risk_manager import can_trade, calc_lot
from src.ai_committee import committee_vote
from src.trader.pool import BrokerPool
from src.signal import parse_tv_alert

app = Flask(__name__)
pool = BrokerPool()

@app.route("/tv", methods=["POST"])
def webhook():
    signal = parse_tv_alert(request.json)
    if not is_kill_window() or news_block(signal["pair"]):
        return "skip", 204
    if sweep_score(signal) < config.MIN_SCORE or not can_trade():
        return "skip", 403
    vote, size_pct = asyncio.run(committee_vote(signal))
    if vote == "FLAT":
        return "flat", 204
    lot = calc_lot(signal["entry"], config.SL_PIPS, size_pct)
    order = dict(symbol=signal["pair"], side=vote.lower(), lot=lot,
                 sl=signal["entry"]-config.SL_PIPS*0.1,
                 tp=signal["entry"]+config.TP_PIPS*0.1)
    asyncio.run(pool.best().market_order(**order))
    return "ok", 200

@app.route("/ping")
def ping():
    return "pong", 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
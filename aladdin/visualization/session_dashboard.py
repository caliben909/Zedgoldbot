# visualization/session_dashboard.py
import pandas as pd
import plotly.graph_objects as go
from datetime import datetime

from config.sessions import SESSIONS


# =========================
# SESSION COLORS
# =========================

SESSION_COLORS = {
    "asia": "rgba(0, 100, 255, 0.15)",
    "london": "rgba(0, 200, 100, 0.15)",
    "new_york": "rgba(255, 100, 100, 0.15)"
}


# =========================
# MAIN DASHBOARD
# =========================

def plot_session_dashboard(
    df: pd.DataFrame,
    session_levels: dict,
    liquidity_events: list = None,
    cisd_events: list = None,
    trades: list = None,
    instrument: str = ""
):
    """
    Visualize sessions, liquidity, CISD, and trades.
    """

    fig = go.Figure()

    # --------
    # Candles
    # --------
    fig.add_trace(go.Candlestick(
        x=df.index,
        open=df["open"],
        high=df["high"],
        low=df["low"],
        close=df["close"],
        name="Price"
    ))

    # --------
    # Session Backgrounds
    # --------
    for session, cfg in SESSIONS.items():
        session_df = df[df["session"] == session]
        if session_df.empty:
            continue

        fig.add_vrect(
            x0=session_df.index[0],
            x1=session_df.index[-1],
            fillcolor=SESSION_COLORS.get(session, "rgba(200,200,200,0.1)"),
            opacity=0.2,
            layer="below",
            line_width=0,
            annotation_text=session.upper(),
            annotation_position="top left"
        )

    # --------
    # Session High / Low Lines
    # --------
    for session, levels in session_levels.items():
        if not levels.get("completed"):
            continue

        high = levels.get("high")
        low = levels.get("low")

        if high:
            fig.add_hline(
                y=high,
                line_dash="dash",
                line_color="red",
                annotation_text=f"{session.upper()} HIGH"
            )

        if low:
            fig.add_hline(
                y=low,
                line_dash="dash",
                line_color="green",
                annotation_text=f"{session.upper()} LOW"
            )

    # --------
    # Liquidity Events
    # --------
    if liquidity_events:
        for ev in liquidity_events:
            fig.add_scatter(
                x=[ev["time"]],
                y=[ev["level_price"]],
                mode="markers",
                marker=dict(
                    size=10,
                    color="orange",
                    symbol="x"
                ),
                name=f"{ev['event_type'].upper()} {ev['session']}"
            )

    # --------
    # CISD Events
    # --------
    if cisd_events:
        for ev in cisd_events:
            fig.add_scatter(
                x=[ev["time"]],
                y=[ev["level"]],
                mode="markers",
                marker=dict(
                    size=12,
                    color="purple",
                    symbol="triangle-up"
                ),
                name=ev["type"]
            )

    # --------
    # Trades
    # --------
    if trades:
        for t in trades:
            fig.add_scatter(
                x=[t["time"]],
                y=[t["entry"]],
                mode="markers",
                marker=dict(
                    size=14,
                    color="blue",
                    symbol="circle"
                ),
                name=f"TRADE {t['direction'].upper()}"
            )

    # --------
    # Layout
    # --------
    fig.update_layout(
        title=f"{instrument} — Session Liquidity Dashboard",
        xaxis_title="Time (UTC)",
        yaxis_title="Price",
        xaxis_rangeslider_visible=False,
        template="plotly_dark",
        height=800
    )

    fig.show()

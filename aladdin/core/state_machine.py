# core/state_machine.py
from enum import Enum
from dataclasses import dataclass
from datetime import datetime
from typing import Optional, List


# =========================
# STATES
# =========================

class MarketState(Enum):
    ACCUMULATION = "accumulation"
    MANIPULATION = "manipulation"
    DISTRIBUTION = "distribution"


# =========================
# STATE SNAPSHOT
# =========================

@dataclass
class StateSnapshot:
    state: MarketState
    timestamp: datetime
    reason: str


# =========================
# STATE MACHINE
# =========================

class MarketStateMachine:
    def __init__(self):
        self.current_state: MarketState = MarketState.ACCUMULATION
        self.last_transition: Optional[datetime] = None
        self.history: List[StateSnapshot] = []

    # -------------------------
    # RESET (NEW SESSION)
    # -------------------------

    def reset(self, now: datetime):
        self.current_state = MarketState.ACCUMULATION
        self.last_transition = now
        self.history.clear()

    # -------------------------
    # UPDATE STATE
    # -------------------------

    def update(
        self,
        liquidity_events: list,
        cisd_event: Optional[dict],
        now: datetime
    ) -> MarketState:
        """
        Progress through market states.
        """

        # -------------------------
        # ACCUMULATION → MANIPULATION
        # -------------------------
        if self.current_state == MarketState.ACCUMULATION:
            if self._liquidity_swept(liquidity_events):
                self._transition(
                    MarketState.MANIPULATION,
                    now,
                    reason="Liquidity sweep detected"
                )

        # -------------------------
        # MANIPULATION → DISTRIBUTION
        # -------------------------
        elif self.current_state == MarketState.MANIPULATION:
            if self._valid_distribution(cisd_event):
                self._transition(
                    MarketState.DISTRIBUTION,
                    now,
                    reason="CISD confirmed after sweep"
                )

        return self.current_state

    # -------------------------
    # TRANSITION HANDLER
    # -------------------------

    def _transition(
        self,
        new_state: MarketState,
        now: datetime,
        reason: str
    ):
        self.current_state = new_state
        self.last_transition = now
        self.history.append(
            StateSnapshot(
                state=new_state,
                timestamp=now,
                reason=reason
            )
        )

    # -------------------------
    # CONDITIONS
    # -------------------------

    def _liquidity_swept(self, events: list) -> bool:
        """
        Requires at least one valid session high/low sweep.
        """
        if not events:
            return False

        return any(
            e["type"] == "liquidity_sweep"
            and e.get("session") in ("asia", "london", "new_york")
            for e in events
        )

    def _valid_distribution(self, cisd_event: Optional[dict]) -> bool:
        """
        Distribution requires clean CISD.
        """
        if not cisd_event:
            return False

        return (
            cisd_event.get("valid") is True
            and cisd_event.get("impulsive") is True
        )

    # -------------------------
    # EXECUTION GATE
    # -------------------------

    def can_execute(self) -> bool:
        """
        Trades are ONLY allowed in distribution.
        """
        return self.current_state == MarketState.DISTRIBUTION
elif s == MarketState.LONDON_CONTEXT and ctx["gap_continuation"]:
    self.state = MarketState.HTF_PDARRAY

elif s == MarketState.HTF_PDARRAY and ctx["poc_aligned"]:
    self.state = MarketState.LTF_CONFIRMATION

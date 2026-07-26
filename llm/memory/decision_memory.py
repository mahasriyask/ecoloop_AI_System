"""Decision Memory module for Eco-Loop Building Agents.

Maintains a rolling window of recent building states and LLM decisions.
Used to inject historical context and trend analysis into future prompts.
"""

import logging
from typing import List, Optional, Tuple

from llm.models import LLMDecision
from simulator.building_state import BuildingState

logger = logging.getLogger(__name__)


class DecisionMemory:
    """Maintains a rolling memory of building states and corresponding LLM decisions."""

    def __init__(self, max_size: int = 5) -> None:
        """Initializes DecisionMemory.

        Args:
            max_size: Maximum number of history cycles to retain.
        """
        self.max_size = max_size
        self._history: List[Tuple[BuildingState, Optional[LLMDecision]]] = []

    def add_state(self, state: BuildingState) -> None:
        """Adds a new state to memory without a decision yet."""
        if len(self._history) > 0:
            last_state, last_dec = self._history[-1]
            if last_dec is None:
                # Replace the last state if it didn't get a decision
                self._history[-1] = (state, None)
                return
        
        self._history.append((state, None))
        if len(self._history) > self.max_size:
            self._history.pop(0)

    def attach_decision(self, decision: LLMDecision) -> None:
        """Attaches a decision to the most recent state in memory."""
        if not self._history:
            logger.warning("Attempted to attach decision to empty memory.")
            return
        
        last_state, _ = self._history[-1]
        self._history[-1] = (last_state, decision)

    def get_history(self) -> List[Tuple[BuildingState, Optional[LLMDecision]]]:
        """Returns the current rolling history.
        
        Returns:
            List of (BuildingState, LLMDecision) tuples.
        """
        return list(self._history)

    def get_recent_states(self) -> List[BuildingState]:
        """Returns the list of recent building states."""
        return [state for state, _ in self._history]

    def get_recent_decisions(self) -> List[LLMDecision]:
        """Returns the list of recent decisions (excluding None)."""
        return [dec for _, dec in self._history if dec is not None]

    def clear(self) -> None:
        """Clears the current memory."""
        self._history.clear()

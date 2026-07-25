"""History Manager module for Eco-Loop Building Agents.

Maintains a bounded historical sequence of BuildingState snapshots generated during
simulation execution runs.
Follows SOLID principles for state history persistence and trend analysis.
"""

import logging
from typing import Any, Dict, List, Optional

from simulator.building_state import BuildingState

logger = logging.getLogger(__name__)


class HistoryManager:
    """Manages historical storage and retrieval of BuildingState snapshots."""

    def __init__(self, max_history_size: int = 100) -> None:
        """Initializes HistoryManager with maximum buffer size.

        Args:
            max_history_size: Maximum number of BuildingState entries to retain.
        """
        self.max_history_size = max_history_size
        self._history: List[BuildingState] = []

    def save_state(self, state: BuildingState) -> None:
        """Appends a new BuildingState instance to history.

        Args:
            state: BuildingState snapshot.
        """
        self._history.append(state)
        if len(self._history) > self.max_history_size:
            self._history.pop(0)
        logger.info("History updated. Total historical records: %d", len(self._history))

    def get_latest(self) -> Optional[BuildingState]:
        """Retrieves the most recent BuildingState entry.

        Returns:
            Optional[BuildingState]: Latest building state snapshot, or None if empty.
        """
        if not self._history:
            return None
        return self._history[-1]

    def get_previous(self) -> Optional[BuildingState]:
        """Retrieves the second most recent BuildingState entry.

        Returns:
            Optional[BuildingState]: Previous building state snapshot, or None if unavailable.
        """
        if len(self._history) < 2:
            return None
        return self._history[-2]

    def get_last_n(self, n: int) -> List[BuildingState]:
        """Retrieves the last n BuildingState entries.

        Args:
            n: Number of records to retrieve.

        Returns:
            List[BuildingState]: Sublist of last n building states.
        """
        if n <= 0:
            return []
        return self._history[-n:]

    def get_trend(self, metric_name: str = "indoor_temperature") -> Dict[str, Any]:
        """Computes trend information (min, max, average, direction) for a state metric.

        Args:
            metric_name: Field name on BuildingState to compute trend for.

        Returns:
            Dict[str, Any]: Dictionary containing trend statistics.
        """
        if not self._history:
            return {"count": 0, "trend": "Unknown"}

        values = []
        for state in self._history:
            val = getattr(state, metric_name, None)
            if isinstance(val, (int, float)):
                values.append(float(val))

        if not values:
            return {"count": 0, "trend": "No numerical data"}

        avg_val = sum(values) / len(values)
        min_val = min(values)
        max_val = max(values)

        direction = "Stable"
        if len(values) >= 2:
            diff = values[-1] - values[0]
            if diff > 0.01:
                direction = "Increasing"
            elif diff < -0.01:
                direction = "Decreasing"

        return {
            "metric": metric_name,
            "count": len(values),
            "latest": values[-1],
            "average": round(avg_val, 2),
            "min": min_val,
            "max": max_val,
            "direction": direction,
        }

    def clear(self) -> None:
        """Clears all stored historical states."""
        self._history.clear()
        logger.debug("BuildingState history cleared.")

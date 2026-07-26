"""Trend Analyzer module for Eco-Loop Building Agents.

Analyzes historical rolling windows from DecisionMemory to compute mathematical trends
for temperature, PMV, energy, and occupancy.
"""

from typing import List, Optional, Tuple

from llm.models import LLMDecision
from simulator.building_state import BuildingState


class TrendAnalyzer:
    """Calculates mathematical trends from historical data."""

    @staticmethod
    def _compute_trend(values: List[float]) -> str:
        """Determines string trend description for a list of numeric values."""
        if len(values) < 2:
            return "Stable (Insufficient History)"
        
        start = values[0]
        end = values[-1]
        diff = end - start
        
        if abs(diff) < 0.1:
            return "Stable"
        elif diff > 0:
            return f"Rising (Net +{diff:.2f})"
        else:
            return f"Falling (Net {diff:.2f})"

    @classmethod
    def analyze_trends(cls, history: List[Tuple[BuildingState, Optional[LLMDecision]]]) -> str:
        """Analyzes historical BuildingStates and returns a formatted trend string."""
        if not history:
            return "No historical trends available."

        states = [s for s, _ in history]
        
        temps = [s.indoor_temperature for s in states]
        energies = [s.energy_consumption for s in states]
        pmvs = [s.pmv for s in states]
        occupancies = [float(s.occupancy) for s in states]

        return (
            f"Indoor Temperature Trend: {cls._compute_trend(temps)}\n"
            f"Energy Consumption Trend: {cls._compute_trend(energies)}\n"
            f"PMV Trend: {cls._compute_trend(pmvs)}\n"
            f"Occupancy Trend: {cls._compute_trend(occupancies)}"
        )

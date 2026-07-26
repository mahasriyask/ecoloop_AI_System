"""Engineering Summary module for Eco-Loop Building Agents.

Precomputes qualitative summaries and classifications of the raw building state.
Offloads basic logic from the LLM to improve reasoning capacity.
"""

from simulator.building_state import BuildingState


class EngineeringSummary:
    """Computes qualitative status classifications for a given BuildingState."""

    @staticmethod
    def get_comfort_status(pmv: float) -> str:
        if pmv < -1.5:
            return "EXTREMELY COLD (Dangerously cold, requires immediate heating)"
        elif pmv < -0.5:
            return "COLD (Below comfort threshold, heating required)"
        elif pmv > 1.5:
            return "EXTREMELY HOT (Dangerously warm, requires immediate cooling)"
        elif pmv > 0.5:
            return "HOT (Above comfort threshold, cooling required)"
        return "COMFORTABLE (Within target -0.5 to +0.5 range)"

    @staticmethod
    def get_humidity_status(humidity: float) -> str:
        if humidity < 30.0:
            return "DRY (Below 30%)"
        elif humidity > 60.0:
            return "HUMID (Above 60%)"
        return "NORMAL (30% - 60%)"

    @staticmethod
    def get_occupancy_status(occupancy: float) -> str:
        occ = int(occupancy)
        if occ == 0:
            return "VACANT (0 occupants)"
        elif occ < 5:
            return f"LOW OCCUPANCY ({occ} occupants)"
        elif occ < 20:
            return f"MEDIUM OCCUPANCY ({occ} occupants)"
        return f"HIGH OCCUPANCY ({occ} occupants)"

    @staticmethod
    def get_hvac_status(energy: float) -> str:
        if energy < 1.0:
            return "IDLE / LOW USAGE"
        elif energy < 5.0:
            return "MODERATE USAGE"
        return "HIGH USAGE"

    @staticmethod
    def get_indoor_vs_outdoor(indoor: float, outdoor: float) -> str:
        diff = indoor - outdoor
        if abs(diff) < 2.0:
            return f"EQUALIZED (Diff: {diff:.1f}°C) - Free cooling/ventilation may be viable."
        if indoor > outdoor:
            return f"INDOOR WARMER (Diff: {diff:.1f}°C)"
        return f"INDOOR COOLER (Diff: {diff:.1f}°C)"

    @staticmethod
    def get_time_of_day_summary(timestamp: str) -> str:
        """Determines whether it is Daytime or Nighttime from simulation timestamp."""
        try:
            if ":" in timestamp:
                parts = timestamp.strip().split(":")
                hour_part = parts[0].split()[-1]
                hour = int(hour_part)
            else:
                hour = 12
            if 6 <= hour < 18:
                return f"DAYTIME ({hour:02d}:00)"
            return f"NIGHTTIME ({hour:02d}:00)"
        except Exception:
            return "DAYTIME (12:00)"

    @classmethod
    def generate_full_summary(cls, state: BuildingState) -> str:
        lines = [
            f"• Time of Day: {cls.get_time_of_day_summary(state.timestamp)}",
            f"• Thermal Comfort: {cls.get_comfort_status(state.pmv)}",
            f"• Occupancy Status: {cls.get_occupancy_status(state.occupancy)}",
            f"• Indoor vs Outdoor Temp: {cls.get_indoor_vs_outdoor(state.indoor_temperature, state.outdoor_temperature)}",
            f"• Relative Humidity Status: {cls.get_humidity_status(state.humidity)}",
            f"• HVAC Load Level: {cls.get_hvac_status(state.energy_consumption)}",
        ]
        return "\n".join(lines)

"""Advanced Filter module for Eco-Loop Dashboard.

Provides multi-criteria filtering of cycle records by cycle range, date,
active IDF version, decision impact, comfort level, and energy saving %.
"""

from typing import Optional
import pandas as pd


class AdvancedFilter:
    """Filters audit DataFrame based on multiple criteria."""

    @staticmethod
    def filter_dataframe(
        df: pd.DataFrame,
        min_cycle: int = 1,
        max_cycle: Optional[int] = None,
        idf_version: Optional[str] = None,
        comfort_level: Optional[str] = None,
        min_saving_pct: float = 0.0,
        search_query: str = ""
    ) -> pd.DataFrame:
        """Applies filters to the audit DataFrame."""
        if df.empty:
            return df

        filtered = df.copy()

        # 1. Cycle range filter
        filtered = filtered[filtered["cycle"] >= min_cycle]
        if max_cycle is not None and max_cycle > 0:
            filtered = filtered[filtered["cycle"] <= max_cycle]

        # 2. IDF version filter
        if idf_version and idf_version != "All":
            filtered = filtered[filtered["active_idf_version"] == idf_version]

        # 3. Minimum saving %
        if min_saving_pct > 0:
            filtered = filtered[filtered["energy_saving_pct"] >= min_saving_pct]

        # 4. Comfort level filter (PMV ranges)
        if comfort_level and comfort_level != "All":
            if comfort_level == "Comfortable":
                filtered = filtered[(filtered["pmv_after"] >= -0.5) & (filtered["pmv_after"] <= 0.5)]
            elif comfort_level == "Cool":
                filtered = filtered[filtered["pmv_after"] < -0.5]
            elif comfort_level == "Warm":
                filtered = filtered[filtered["pmv_after"] > 0.5]

        # 5. Search query filter
        if search_query:
            q = search_query.lower()
            filtered = filtered[
                filtered["plan_id"].astype(str).str.lower().str.contains(q) |
                filtered["model_name"].astype(str).str.lower().str.contains(q) |
                filtered["reasoning"].astype(str).str.lower().str.contains(q)
            ]

        return filtered

"""Metrics Provider for Eco-Loop Dashboard.

Computes aggregated KPIs, energy savings stats, comfort scores, and performance metrics.
"""

from typing import Any, Dict
import pandas as pd


class MetricsProvider:
    """Computes summary statistics and KPI aggregations for the UI layer."""

    @staticmethod
    def compute_kpis(df: pd.DataFrame) -> Dict[str, Any]:
        """Calculates global system KPIs for Section 10.

        Args:
            df: Filtered or full audit DataFrame.

        Returns:
            Dict containing aggregated KPI metrics.
        """
        if df.empty:
            return {
                "total_cycles": 0,
                "total_runtime_s": 0.0,
                "total_simulations": 0,
                "total_decisions": 0,
                "avg_decision_time_ms": 0.0,
                "avg_simulation_time_ms": 0.0,
                "total_energy_saved_kwh": 0.0,
                "avg_comfort_pmv": 0.0,
                "rollback_count": 0,
                "retry_count": 0,
            }

        total_cycles = len(df)
        total_simulations = total_cycles  # Each cycle runs 1 simulation
        total_decisions = total_cycles
        
        avg_decision_time = df["execution_time_ms"].mean()
        avg_sim_time = df["simulation_time_ms"].mean()

        # Cumulative energy difference: sum(energy_before - energy_after)
        saved_series = df["energy_before"] - df["energy_after"]
        total_energy_saved = saved_series.clip(lower=0.0).sum()

        avg_pmv = df["pmv_after"].where(df["pmv_after"] != 0.0, df["pmv_before"]).mean()

        rollback_count = (df["rollback_status"] == "Successful").sum()

        total_runtime_ms = df["execution_time_ms"].sum() + df["simulation_time_ms"].sum()

        return {
            "total_cycles": total_cycles,
            "total_runtime_s": round(total_runtime_ms / 1000.0, 2),
            "total_simulations": total_simulations,
            "total_decisions": total_decisions,
            "avg_decision_time_ms": round(avg_decision_time, 2),
            "avg_simulation_time_ms": round(avg_sim_time, 2),
            "total_energy_saved_kwh": round(total_energy_saved, 2),
            "avg_comfort_pmv": round(avg_pmv, 2),
            "rollback_count": int(rollback_count),
            "retry_count": 0,
        }

    @staticmethod
    def compute_energy_analytics(df: pd.DataFrame) -> Dict[str, float]:
        """Calculates Energy Analytics values for Section 3."""
        if df.empty:
            return {
                "current_energy": 0.0,
                "baseline_energy": 0.0,
                "optimized_energy": 0.0,
                "energy_saved": 0.0,
                "energy_saving_pct": 0.0,
                "avg_saving_pct": 0.0,
                "best_saving_pct": 0.0,
                "total_saving": 0.0,
            }

        first_row = df.iloc[0]
        last_row = df.iloc[-1]

        baseline_energy = first_row["energy_before"]
        current_energy = last_row["energy_after"] if last_row["energy_after"] > 0 else last_row["energy_before"]

        saved_diff = baseline_energy - current_energy
        saved_pct = (saved_diff / baseline_energy * 100.0) if baseline_energy > 0 else 0.0

        avg_saving_pct = df["energy_saving_pct"].mean()
        best_saving_pct = df["energy_saving_pct"].max()

        total_saved_kwh = (df["energy_before"] - df["energy_after"]).clip(lower=0.0).sum()

        return {
            "current_energy": round(current_energy, 2),
            "baseline_energy": round(baseline_energy, 2),
            "optimized_energy": round(current_energy, 2),
            "energy_saved": round(max(0.0, saved_diff), 2),
            "energy_saving_pct": round(saved_pct, 2),
            "avg_saving_pct": round(avg_saving_pct, 2),
            "best_saving_pct": round(best_saving_pct, 2),
            "total_saving": round(total_saved_kwh, 2),
        }

    @staticmethod
    def compute_comfort_analytics(df: pd.DataFrame) -> Dict[str, Any]:
        """Calculates Comfort Analytics for Section 4."""
        if df.empty:
            return {
                "current_pmv": 0.0,
                "comfort_zone": "Target (-0.5 to +0.5)",
                "comfort_score": 100,
                "comfort_status": "Comfortable",
            }

        last_row = df.iloc[-1]
        pmv = last_row["pmv_after"] if last_row["pmv_after"] != 0.0 else last_row["pmv_before"]

        # PMV comfort score calculation (100 = perfect 0.0 PMV)
        comfort_score = max(0, int(100 - (abs(pmv) * 50)))

        if pmv < -1.5:
            status = "Extremely Cold"
        elif -1.5 <= pmv < -0.5:
            status = "Slightly Cold"
        elif -0.5 <= pmv <= 0.5:
            status = "Comfortable"
        elif 0.5 < pmv <= 1.5:
            status = "Slightly Warm"
        else:
            status = "Extremely Hot"

        return {
            "current_pmv": round(pmv, 2),
            "comfort_zone": "-0.5 ≤ PMV ≤ +0.5",
            "comfort_score": comfort_score,
            "comfort_status": status,
        }

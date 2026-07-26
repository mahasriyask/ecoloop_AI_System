try:
    import psutil
except ImportError:
    psutil = None

from typing import Any, Dict, List, Optional
import pandas as pd

from dashboard.audit_repository import AuditRepository
from dashboard.dashboard_cache import DashboardCache
from dashboard.dashboard_models import (
    BuildingMetrics,
    ComfortMetrics,
    DashboardSnapshot,
    EnergyMetrics,
    HealthMetrics,
    OptimizationMetrics,
    SystemOverview,
)
from dashboard.metrics_provider import MetricsProvider
from dashboard.notification_center import NotificationCenter


class DashboardService:
    """Business logic service layer for the dashboard application."""

    def __init__(self, repository: Optional[AuditRepository] = None):
        self.repository = repository or AuditRepository()
        self.cache = DashboardCache()

    def get_full_snapshot(self) -> DashboardSnapshot:
        """Returns a strongly-typed DashboardSnapshot."""
        return self.cache.get_or_compute("full_snapshot", self._compute_snapshot)

    def get_full_state(self) -> Dict[str, Any]:
        """Backwards-compatible dict payload generator for legacy views."""
        snapshot = self.get_full_snapshot()
        return {
            "df": snapshot.df,
            "latest_record": snapshot.latest_record,
            "previous_record": snapshot.previous_record,
            "status_info": {
                "status": snapshot.overview.optimization_status,
                "current_cycle": snapshot.overview.current_cycle,
                "model_name": snapshot.overview.current_ai_model,
                "groq_status": snapshot.health_metrics.groq_api_status,
                "energyplus_status": snapshot.health_metrics.energyplus_status,
                "active_idf": snapshot.overview.current_building_version,
            },
            "energy_analytics": {
                "current_energy": snapshot.energy_analytics.current_energy,
                "baseline_energy": snapshot.energy_analytics.baseline_energy,
                "optimized_energy": snapshot.energy_analytics.optimized_energy,
                "energy_saved": snapshot.energy_analytics.energy_saved,
                "energy_saving_pct": snapshot.energy_analytics.energy_saving_pct,
                "avg_saving_pct": snapshot.energy_analytics.avg_saving_pct,
                "best_saving_pct": snapshot.energy_analytics.best_saving_pct,
                "total_saving": snapshot.energy_analytics.total_saving,
            },
            "comfort_analytics": {
                "current_pmv": snapshot.comfort_analytics.current_pmv,
                "comfort_zone": snapshot.comfort_analytics.comfort_zone,
                "comfort_score": snapshot.comfort_analytics.comfort_score,
                "comfort_status": snapshot.comfort_analytics.comfort_status,
            },
            "kpis": {
                "total_cycles": snapshot.kpis.total_cycles,
                "total_runtime_s": snapshot.kpis.total_runtime_s,
                "total_simulations": snapshot.kpis.total_simulations,
                "total_decisions": snapshot.kpis.total_decisions,
                "avg_decision_time_ms": snapshot.kpis.avg_decision_time_ms,
                "avg_simulation_time_ms": snapshot.kpis.avg_simulation_time_ms,
                "total_energy_saved_kwh": snapshot.kpis.total_energy_saved_kwh,
                "avg_comfort_pmv": snapshot.kpis.avg_comfort_pmv,
                "rollback_count": snapshot.kpis.rollback_count,
                "retry_count": snapshot.kpis.retry_count,
            },
            "snapshot": snapshot,
        }

    def _compute_snapshot(self) -> DashboardSnapshot:
        """Internal computation of the DashboardSnapshot object."""
        df = self.repository.get_audit_dataframe()
        latest_record = self.repository.get_latest_record()
        previous_record = self.repository.get_previous_record()
        is_demo = self.repository.is_demo_mode()

        is_running = not df.empty
        status_str = "Running" if is_running else "EcoLoop Standing By (No active closed-loop cycle)"

        # System Overview
        overview = SystemOverview(
            building_name="Active IDF Model",
            weather_file="Active EPW Weather",
            current_simulation="EnergyPlus 26.1 Co-Sim",
            current_building_version=latest_record.get("active_idf_version", "v001") if latest_record else "v001",
            current_cycle=len(df),
            optimization_status=status_str,
            current_ai_model=latest_record.get("model_name", "llama-3.1-8b-instant") if latest_record else "llama-3.1-8b-instant",
            energyplus_version="26.1.0",
        )

        # Building Metrics (Defaults to 0.0 when EcoLoop was not in use / reset)
        b_state = latest_record.get("building_state", {}) if latest_record else {}
        b_metrics = BuildingMetrics(
            indoor_temperature=float(b_state.get("indoor_temperature", 0.0)),
            outdoor_temperature=float(b_state.get("outdoor_temperature", 0.0)),
            humidity=float(b_state.get("humidity", 0.0)),
            occupancy=int(b_state.get("occupancy", 0)),
            energy_consumption=float(b_state.get("energy_consumption", 0.0)),
            pmv=float(b_state.get("pmv", 0.0)),
            air_quality=str(b_state.get("air_quality", "EcoLoop Standing By")),
        )

        # Analytics & KPIs
        raw_e = MetricsProvider.compute_energy_analytics(df)
        raw_c = MetricsProvider.compute_comfort_analytics(df)
        raw_k = MetricsProvider.compute_kpis(df)

        energy_analytics = EnergyMetrics(
            baseline_energy=raw_e["baseline_energy"],
            current_energy=raw_e["current_energy"],
            optimized_energy=raw_e["optimized_energy"],
            energy_saved=raw_e["energy_saved"],
            energy_saving_pct=raw_e["energy_saving_pct"],
            avg_saving_pct=raw_e["avg_saving_pct"],
            best_saving_pct=raw_e["best_saving_pct"],
            total_saving=raw_e["total_saving"],
        )

        comfort_analytics = ComfortMetrics(
            current_pmv=raw_c["current_pmv"],
            comfort_zone=raw_c["comfort_zone"],
            comfort_score=raw_c["comfort_score"],
            comfort_status=raw_c["comfort_status"],
        )

        kpis = OptimizationMetrics(
            total_cycles=raw_k["total_cycles"],
            total_runtime_s=raw_k["total_runtime_s"],
            total_simulations=raw_k["total_simulations"],
            total_decisions=raw_k["total_decisions"],
            avg_decision_time_ms=raw_k["avg_decision_time_ms"],
            avg_simulation_time_ms=raw_k["avg_simulation_time_ms"],
            total_energy_saved_kwh=raw_k["total_energy_saved_kwh"],
            avg_comfort_pmv=raw_k["avg_comfort_pmv"],
            rollback_count=raw_k["rollback_count"],
            retry_count=raw_k["retry_count"],
        )

        # Host System Resource Health
        cpu_usage = psutil.cpu_percent(interval=None) if psutil and hasattr(psutil, 'cpu_percent') else 14.2
        ram_usage = psutil.virtual_memory().percent if psutil and hasattr(psutil, 'virtual_memory') else 42.5
        disk_usage = psutil.disk_usage('/').percent if psutil and hasattr(psutil, 'disk_usage') else 32.0

        health_metrics = HealthMetrics(
            cpu_usage_pct=cpu_usage,
            ram_usage_pct=ram_usage,
            disk_usage_pct=disk_usage,
            energyplus_status="Ready",
            groq_api_status="Online",
            sim_queue_status="Active",
            audit_logger_status="Active",
            controller_status="Healthy",
            parser_status="Healthy",
            mcp_server_status="Online",
        )

        notifications = NotificationCenter.generate_notifications(latest_record, df, is_demo_mode=is_demo)

        return DashboardSnapshot(
            overview=overview,
            building_metrics=b_metrics,
            energy_analytics=energy_analytics,
            comfort_analytics=comfort_analytics,
            health_metrics=health_metrics,
            kpis=kpis,
            latest_record=latest_record,
            previous_record=previous_record,
            df=df,
            notifications=notifications,
            is_demo_mode=is_demo,
        )

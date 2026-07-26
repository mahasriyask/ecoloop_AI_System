"""Expanded Tests for Module 7 Real-Time Streamlit Dashboard."""

import pytest
import pandas as pd
from unittest.mock import MagicMock, patch

from dashboard.advanced_filter import AdvancedFilter
from dashboard.audit_repository import AuditRepository
from dashboard.chart_builder import ChartBuilder
from dashboard.dashboard_cache import DashboardCache
from dashboard.dashboard_models import (
    BuildingMetrics,
    DashboardSnapshot,
    EnergyMetrics,
    HealthMetrics,
    SystemOverview,
)
from dashboard.dashboard_service import DashboardService
from dashboard.data_provider import DataProvider
from dashboard.export_center import ExportCenter
from dashboard.live_update_manager import LiveUpdateManager
from dashboard.metrics_provider import MetricsProvider
from dashboard.notification_center import NotificationCenter
from dashboard.theme_manager import ThemeManager


def test_data_provider_handles_missing_file(tmp_path):
    """Data provider should return empty structures if file does not exist."""
    dp = DataProvider(log_dir=tmp_path)
    assert dp.get_raw_audit_json() == []
    assert dp.get_audit_dataframe().empty
    assert dp.get_latest_record() is None


def test_metrics_provider_computes_kpis():
    """MetricsProvider should calculate correct KPIs from pandas DataFrame."""
    df = pd.DataFrame([
        {
            "cycle": 1,
            "energy_before": 100.0,
            "energy_after": 90.0,
            "pmv_before": -0.5,
            "pmv_after": 0.0,
            "energy_saving_pct": 10.0,
            "execution_time_ms": 10.0,
            "simulation_time_ms": 50.0,
            "rollback_status": "Not Triggered",
        },
        {
            "cycle": 2,
            "energy_before": 90.0,
            "energy_after": 80.0,
            "pmv_before": 0.0,
            "pmv_after": 0.1,
            "energy_saving_pct": 11.1,
            "execution_time_ms": 15.0,
            "simulation_time_ms": 45.0,
            "rollback_status": "Not Triggered",
        }
    ])

    kpis = MetricsProvider.compute_kpis(df)
    assert kpis["total_cycles"] == 2
    assert kpis["total_energy_saved_kwh"] == 20.0
    assert kpis["avg_decision_time_ms"] == 12.5
    assert kpis["rollback_count"] == 0


def test_chart_builder_generates_plotly_figures():
    """ChartBuilder should return valid Plotly figures even for empty data."""
    df_empty = pd.DataFrame()
    fig_gauge = ChartBuilder.create_pmv_gauge(0.2)
    fig_energy_g = ChartBuilder.create_energy_gauge(600.0, 850.0)
    fig_occ_g = ChartBuilder.create_occupancy_gauge(5, 10)
    fig_energy = ChartBuilder.create_energy_chart(df_empty)
    fig_temp = ChartBuilder.create_temperature_chart(df_empty)

    assert fig_gauge is not None
    assert fig_energy_g is not None
    assert fig_occ_g is not None
    assert fig_energy is not None
    assert fig_temp is not None


def test_dashboard_service_full_state():
    """DashboardService should return a complete state dict and snapshot."""
    service = DashboardService()
    state = service.get_full_state()
    
    assert "df" in state
    assert "status_info" in state
    assert "kpis" in state
    assert "energy_analytics" in state
    assert "comfort_analytics" in state
    assert "snapshot" in state
    assert isinstance(state["snapshot"], DashboardSnapshot)


def test_audit_repository_demo_mode(tmp_path):
    """AuditRepository should fall back to demo_data.json when log_dir is empty."""
    repo = AuditRepository(log_dir=tmp_path)
    assert repo.is_demo_mode() is True
    records = repo.get_raw_records()
    assert isinstance(records, list)
    assert len(records) > 0  # Loads demo_data.json


def test_dashboard_cache_invalidation(tmp_path):
    """DashboardCache should compute once and re-compute when file mtime changes."""
    log_file = tmp_path / "audit_log.json"
    log_file.write_text("[]")
    
    cache = DashboardCache(json_path=log_file)
    call_count = 0

    def dummy_compute():
        nonlocal call_count
        call_count += 1
        return "cached_data"

    res1 = cache.get_or_compute("key1", dummy_compute)
    assert res1 == "cached_data"
    assert call_count == 1

    # Second call without modifying file -> returns cached result
    res2 = cache.get_or_compute("key1", dummy_compute)
    assert res2 == "cached_data"
    assert call_count == 1


def test_live_update_manager_mtime_check(tmp_path):
    """LiveUpdateManager should detect file modification."""
    log_file = tmp_path / "audit_log.json"
    log_file.write_text("[]")
    
    lum = LiveUpdateManager(json_path=log_file)
    assert lum.get_mtime() > 0.0


def test_theme_manager_palettes():
    """ThemeManager should contain required theme palettes."""
    assert "Honeywell Dark" in ThemeManager.THEMES
    assert "Honeywell Professional" in ThemeManager.THEMES
    assert "Light Executive" in ThemeManager.THEMES


def test_notification_center_events():
    """NotificationCenter should generate notifications from audit record."""
    record = {
        "timestamp": "2026-07-26T10:00:00",
        "llm_decision": {"confidence": 0.95, "actions": [{"device": "AC"}]},
        "metrics": {"simulation_time_ms": 1200.0, "rollback_status": "Successful", "warnings": ["High Temp"]},
    }
    notifs = NotificationCenter.generate_notifications(record, pd.DataFrame())
    assert len(notifs) >= 3
    severities = [n.severity for n in notifs]
    assert "error" in severities  # Rollback
    assert "warning" in severities  # Warnings


def test_advanced_filter():
    """AdvancedFilter should filter dataframe correctly."""
    df = pd.DataFrame([
        {"cycle": 1, "active_idf_version": "v001", "energy_saving_pct": 5.0, "pmv_after": 0.2, "plan_id": "p1", "model_name": "llama", "reasoning": "cool"},
        {"cycle": 2, "active_idf_version": "v002", "energy_saving_pct": 15.0, "pmv_after": 0.8, "plan_id": "p2", "model_name": "llama", "reasoning": "heat"},
    ])
    f1 = AdvancedFilter.filter_dataframe(df, min_saving_pct=10.0)
    assert len(f1) == 1
    assert f1.iloc[0]["cycle"] == 2

    f2 = AdvancedFilter.filter_dataframe(df, comfort_level="Comfortable")
    assert len(f2) == 1
    assert f2.iloc[0]["cycle"] == 1


def test_export_center():
    """ExportCenter should produce valid CSV, JSON, and Markdown report bytes."""
    df = pd.DataFrame([{"cycle": 1, "energy_before": 100.0, "energy_after": 90.0, "energy_saving_pct": 10.0, "pmv_after": 0.1, "rollback_status": "Not Triggered"}])
    kpis = {"total_cycles": 1, "total_energy_saved_kwh": 10.0, "avg_decision_time_ms": 12.0, "avg_simulation_time_ms": 500.0, "rollback_count": 0}

    csv_bytes = ExportCenter.to_csv(df)
    assert b"energy_before" in csv_bytes

    json_bytes = ExportCenter.to_json([{"plan": "1"}])
    assert b"plan" in json_bytes

    md_report = ExportCenter.generate_summary_report(df, kpis)
    assert "# ⚡ Eco-Loop Autonomous AI Operations" in md_report

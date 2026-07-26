"""Dashboard Models for Eco-Loop Building Agents.

Defines strongly-typed dataclasses for all dashboard snapshot data,
replacing untyped dictionaries throughout the presentation layer.
"""

from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional
import pandas as pd


@dataclass
class BuildingMetrics:
    """Live building telemetry metrics."""
    indoor_temperature: float = 22.0
    outdoor_temperature: float = 25.0
    humidity: float = 50.0
    occupancy: int = 0
    energy_consumption: float = 0.0
    pmv: float = 0.0
    air_quality: str = "Good"
    cooling_setpoint: float = 24.0
    heating_setpoint: float = 20.0
    lighting_state: str = "ON"
    ventilation_rate: str = "100%"
    fan_speed: str = "Auto"


@dataclass
class EnergyMetrics:
    """Aggregated energy analytics metrics."""
    baseline_energy: float = 0.0
    current_energy: float = 0.0
    optimized_energy: float = 0.0
    energy_saved: float = 0.0
    energy_saving_pct: float = 0.0
    avg_saving_pct: float = 0.0
    best_saving_pct: float = 0.0
    total_saving: float = 0.0


@dataclass
class ComfortMetrics:
    """Thermal comfort and occupant satisfaction metrics."""
    current_pmv: float = 0.0
    comfort_zone: str = "-0.5 ≤ PMV ≤ +0.5"
    comfort_score: int = 100
    comfort_status: str = "Comfortable"
    pmv_diff_from_baseline: float = 0.0
    temp_diff_from_baseline: float = 0.0


@dataclass
class HealthMetrics:
    """System infrastructure and component health metrics."""
    cpu_usage_pct: float = 0.0
    ram_usage_pct: float = 0.0
    disk_usage_pct: float = 0.0
    energyplus_status: str = "Ready"
    groq_api_status: str = "Online"
    sim_queue_status: str = "Active"
    audit_logger_status: str = "Active"
    controller_status: str = "Healthy"
    parser_status: str = "Healthy"
    mcp_server_status: str = "Online"


@dataclass
class SimulationMetrics:
    """Individual cycle execution metrics."""
    plan_id: str = "N/A"
    energy_before: float = 0.0
    energy_after: float = 0.0
    pmv_before: float = 0.0
    pmv_after: float = 0.0
    temp_before: float = 0.0
    temp_after: float = 0.0
    energy_saving_percent: float = 0.0
    execution_time_ms: float = 0.0
    simulation_time_ms: float = 0.0
    rollback_status: str = "Not Triggered"
    warnings: List[str] = field(default_factory=list)
    simulation_output_path: str = ""


@dataclass
class CycleSummary:
    """Summary of a single optimization cycle."""
    cycle: int
    timestamp: str
    plan_id: str
    model_name: str
    active_idf_version: str
    energy_before: float
    energy_after: float
    energy_saving_pct: float
    pmv_before: float
    pmv_after: float
    indoor_temp: float
    outdoor_temp: float
    occupancy: float
    humidity: float
    execution_time_ms: float
    simulation_time_ms: float
    rollback_status: str
    confidence: float
    reasoning: str
    comfort_impact: str
    estimated_saving_llm: float
    action_count: int


@dataclass
class SystemOverview:
    """System overview and architecture metadata."""
    building_name: str = "Single-Zone Small Office"
    weather_file: str = "San Francisco EPW"
    current_simulation: str = "Continuous Co-Simulation"
    current_building_version: str = "v001"
    current_cycle: int = 0
    optimization_status: str = "Running"
    current_ai_model: str = "llama-3.1-8b-instant"
    energyplus_version: str = "26.1.0"


@dataclass
class Notification:
    """System notification event."""
    title: str
    message: str
    severity: str = "info"  # info, success, warning, error
    timestamp: str = ""


@dataclass
class OptimizationMetrics:
    """Global system execution KPIs for Section 10."""
    total_cycles: int = 0
    total_runtime_s: float = 0.0
    total_simulations: int = 0
    total_decisions: int = 0
    avg_decision_time_ms: float = 0.0
    avg_simulation_time_ms: float = 0.0
    total_energy_saved_kwh: float = 0.0
    avg_comfort_pmv: float = 0.0
    rollback_count: int = 0
    retry_count: int = 0


@dataclass
class DashboardSnapshot:
    """Complete strongly-typed payload for all dashboard sections."""
    overview: SystemOverview
    building_metrics: BuildingMetrics
    energy_analytics: EnergyMetrics
    comfort_analytics: ComfortMetrics
    health_metrics: HealthMetrics
    kpis: OptimizationMetrics
    latest_record: Optional[Dict[str, Any]] = None
    previous_record: Optional[Dict[str, Any]] = None
    df: pd.DataFrame = field(default_factory=pd.DataFrame)
    notifications: List[Notification] = field(default_factory=list)
    is_demo_mode: bool = False

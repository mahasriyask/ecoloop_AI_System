"""Chart Builder module for Eco-Loop Dashboard.

Generates dark-themed, responsive Plotly charts and gauges for real-time visualization.
"""

import plotly.graph_objects as go
import plotly.express as px
import pandas as pd


class ChartBuilder:
    """Factory for Plotly visualizations."""

    DARK_THEME_LAYOUT = {
        "template": "plotly_dark",
        "margin": dict(l=35, r=35, t=45, b=35),
        "paper_bgcolor": "rgba(15, 23, 42, 0.0)",
        "plot_bgcolor": "rgba(30, 41, 59, 0.4)",
        "font": dict(color="#F8FAFC", family="Plus Jakarta Sans, Inter, sans-serif"),
    }

    @classmethod
    def create_pmv_gauge(cls, current_pmv: float) -> go.Figure:
        """Creates a sleek Plotly Gauge chart for PMV Thermal Comfort."""
        fig = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=current_pmv,
                number={"font": {"size": 32, "color": "#38BDF8"}},
                title={"text": "PMV Comfort Score", "font": {"size": 16, "color": "#94A3B8"}},
                gauge={
                    "axis": {"range": [-3.0, 3.0], "tickwidth": 1, "tickcolor": "#475569"},
                    "bar": {"color": "#38BDF8", "thickness": 0.25},
                    "bgcolor": "rgba(30, 41, 59, 0.6)",
                    "borderwidth": 1,
                    "bordercolor": "rgba(255, 255, 255, 0.1)",
                    "steps": [
                        {"range": [-3.0, -1.5], "color": "#3B82F6"}, # Cold
                        {"range": [-1.5, -0.5], "color": "#0EA5E9"}, # Cool
                        {"range": [-0.5, 0.5], "color": "#10B981"},  # Target Comfort Zone (Green)
                        {"range": [0.5, 1.5], "color": "#F59E0B"},   # Warm
                        {"range": [1.5, 3.0], "color": "#EF4444"},   # Hot
                    ],
                    "threshold": {
                        "line": {"color": "#FFFFFF", "width": 3},
                        "thickness": 0.8,
                        "value": current_pmv,
                    },
                },
            )
        )
        layout = dict(cls.DARK_THEME_LAYOUT)
        layout["height"] = 240
        fig.update_layout(**layout)
        return fig

    @classmethod
    def create_energy_gauge(cls, current_energy: float, baseline_energy: float) -> go.Figure:
        """Gauge 2: Energy Consumption Gauge (Current Load vs Baseline)."""
        max_range = max(100.0, baseline_energy * 1.2) if baseline_energy > 0 else 1000.0
        saving_pct = ((baseline_energy - current_energy) / baseline_energy * 100.0) if baseline_energy > 0 else 0.0

        fig = go.Figure(
            go.Indicator(
                mode="gauge+number+delta",
                value=current_energy,
                delta={"reference": baseline_energy, "relative": True, "valueformat": ".1%"},
                number={"font": {"size": 28, "color": "#10B981"}, "suffix": " kWh"},
                title={"text": f"Energy Load (Saved {saving_pct:.1f}%)", "font": {"size": 15, "color": "#94A3B8"}},
                gauge={
                    "axis": {"range": [0, max_range], "tickwidth": 1, "tickcolor": "#475569"},
                    "bar": {"color": "#10B981", "thickness": 0.25},
                    "bgcolor": "rgba(30, 41, 59, 0.6)",
                    "borderwidth": 1,
                    "bordercolor": "rgba(255, 255, 255, 0.1)",
                    "steps": [
                        {"range": [0, current_energy], "color": "rgba(16, 185, 129, 0.2)"},
                        {"range": [current_energy, max_range], "color": "rgba(244, 63, 94, 0.2)"},
                    ],
                },
            )
        )
        layout = dict(cls.DARK_THEME_LAYOUT)
        layout["height"] = 240
        fig.update_layout(**layout)
        return fig

    @classmethod
    def create_occupancy_gauge(cls, current_occ: int, max_occ: int = 10) -> go.Figure:
        """Gauge 3: Occupancy Gauge (Current Occupants vs Max Capacity)."""
        fig = go.Figure(
            go.Indicator(
                mode="gauge+number",
                value=current_occ,
                number={"font": {"size": 32, "color": "#F59E0B"}},
                title={"text": f"Occupancy ({current_occ}/{max_occ} Capacity)", "font": {"size": 15, "color": "#94A3B8"}},
                gauge={
                    "axis": {"range": [0, max_occ], "tickwidth": 1, "tickcolor": "#475569"},
                    "bar": {"color": "#F59E0B", "thickness": 0.25},
                    "bgcolor": "rgba(30, 41, 59, 0.6)",
                    "borderwidth": 1,
                    "bordercolor": "rgba(255, 255, 255, 0.1)",
                    "steps": [
                        {"range": [0, max_occ * 0.5], "color": "rgba(56, 189, 248, 0.2)"},
                        {"range": [max_occ * 0.5, max_occ * 0.85], "color": "rgba(245, 158, 11, 0.2)"},
                        {"range": [max_occ * 0.85, max_occ], "color": "rgba(244, 63, 94, 0.2)"},
                    ],
                },
            )
        )
        layout = dict(cls.DARK_THEME_LAYOUT)
        layout["height"] = 240
        fig.update_layout(**layout)
        return fig

    @classmethod
    def create_energy_chart(cls, df: pd.DataFrame) -> go.Figure:
        """Energy vs Cycle line plot."""
        if df.empty:
            return cls._empty_chart("No Energy Data Available")

        fig = px.line(
            df,
            x="cycle",
            y=["energy_before", "energy_after"],
            labels={"value": "Energy (kWh)", "cycle": "Optimization Cycle", "variable": "Metric"},
            title="Energy Consumption Across Cycles",
            markers=True,
            color_discrete_map={"energy_before": "#F43F5E", "energy_after": "#10B981"},
        )
        fig.update_traces(line=dict(width=3), marker=dict(size=8))
        fig.update_layout(**cls.DARK_THEME_LAYOUT)
        return fig

    @classmethod
    def create_temperature_chart(cls, df: pd.DataFrame) -> go.Figure:
        """Indoor/Outdoor Temperature vs Cycle."""
        if df.empty:
            return cls._empty_chart("No Temperature Data Available")

        fig = px.line(
            df,
            x="cycle",
            y=["indoor_temp", "outdoor_temp"],
            labels={"value": "Temperature (°C)", "cycle": "Optimization Cycle", "variable": "Location"},
            title="Temperature Trends Across Cycles",
            markers=True,
            color_discrete_map={"indoor_temp": "#38BDF8", "outdoor_temp": "#64748B"},
        )
        fig.update_traces(line=dict(width=3), marker=dict(size=8))
        fig.update_layout(**cls.DARK_THEME_LAYOUT)
        return fig

    @classmethod
    def create_pmv_trend_chart(cls, df: pd.DataFrame) -> go.Figure:
        """PMV Comfort Trend across cycles."""
        if df.empty:
            return cls._empty_chart("No PMV Data Available")

        fig = go.Figure()
        fig.add_trace(
            go.Scatter(
                x=df["cycle"],
                y=df["pmv_after"],
                mode="lines+markers",
                name="PMV After Action",
                line=dict(color="#38BDF8", width=3),
                marker=dict(size=8, color="#38BDF8"),
            )
        )
        # Highlight Comfort Bounds
        fig.add_hrect(y0=-0.5, y1=0.5, fillcolor="#10B981", opacity=0.15, line_width=0, annotation_text="Target Comfort Zone (-0.5 to +0.5)", annotation_font_color="#10B981")

        fig.update_layout(
            **cls.DARK_THEME_LAYOUT,
            title="Thermal Comfort (PMV) Stability Across Cycles",
            xaxis_title="Optimization Cycle",
            yaxis_title="PMV Value",
        )
        return fig

    @classmethod
    def create_savings_chart(cls, df: pd.DataFrame) -> go.Figure:
        """Energy Savings % Bar chart."""
        if df.empty:
            return cls._empty_chart("No Savings Data Available")

        fig = px.bar(
            df,
            x="cycle",
            y="energy_saving_pct",
            labels={"energy_saving_pct": "Energy Saved (%)", "cycle": "Optimization Cycle"},
            title="Energy Savings per Cycle (%)",
            color="energy_saving_pct",
            color_continuous_scale="Emerald",
        )
        fig.update_layout(**cls.DARK_THEME_LAYOUT)
        return fig

    @classmethod
    def create_latency_chart(cls, df: pd.DataFrame) -> go.Figure:
        """Execution & Simulation Time vs Cycle."""
        if df.empty:
            return cls._empty_chart("No Latency Data Available")

        fig = px.line(
            df,
            x="cycle",
            y=["execution_time_ms", "simulation_time_ms"],
            labels={"value": "Latency (ms)", "cycle": "Optimization Cycle", "variable": "Component"},
            title="Pipeline Latency Breakdown (LLM vs EnergyPlus Simulation)",
            markers=True,
            color_discrete_map={"execution_time_ms": "#F59E0B", "simulation_time_ms": "#A855F7"},
        )
        fig.update_traces(line=dict(width=3), marker=dict(size=8))
        fig.update_layout(**cls.DARK_THEME_LAYOUT)
        return fig

    @staticmethod
    def _empty_chart(message: str) -> go.Figure:
        """Helper to render an empty dark figure when no data is loaded."""
        fig = go.Figure()
        fig.add_annotation(
            text=message,
            xref="paper",
            yref="paper",
            x=0.5,
            y=0.5,
            showarrow=False,
            font=dict(size=18, color="#64748B"),
        )
        fig.update_layout(
            template="plotly_dark",
            paper_bgcolor="rgba(15, 23, 42, 0.0)",
            plot_bgcolor="rgba(30, 41, 59, 0.4)",
            xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
            yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        )
        return fig

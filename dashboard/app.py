"""Eco-Loop Building Agents - Autonomous AI Operations Dashboard (Module 7).

Streamlit application providing live visualization of real-time EnergyPlus telemetry,
Llama 3.1 decision-making, comfort optimization, and full system health audit history.
"""

import sys
from pathlib import Path

# Add project root to sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

import textwrap
import streamlit as st
import pandas as pd

from config import load_config
from dashboard.advanced_filter import AdvancedFilter
from dashboard.chart_builder import ChartBuilder
from dashboard.dashboard_controller import DashboardController
from dashboard.export_center import ExportCenter
from dashboard.live_update_manager import LiveUpdateManager
from dashboard.theme_manager import ThemeManager
from dashboard.ui_components import UIComponents

# Set Page Config
st.set_page_config(
    page_title="Eco-Loop AI Monitoring Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)


def main():
    config = load_config()
    controller = DashboardController()

    # Sidebar Theme & Controls
    st.sidebar.title("🎛️ Operations Control")
    selected_theme = st.sidebar.selectbox("Dashboard Theme", list(ThemeManager.THEMES.keys()), index=0)
    ThemeManager.apply_theme(selected_theme)

    auto_refresh = st.sidebar.checkbox("Auto-Refresh Telemetry", value=True)
    if st.sidebar.button("🔄 Trigger Manual Refresh"):
        st.rerun()

    # Live Update Monitoring
    if auto_refresh:
        LiveUpdateManager.setup_autorefresh(interval_ms=4000)

    st.sidebar.divider()
    st.sidebar.markdown("### ⚙️ System Architecture")
    st.sidebar.write(f"• **LLM Model**: `{config.llm.model}`")
    st.sidebar.write(f"• **Co-Simulator**: `EnergyPlus 26.1`")
    st.sidebar.write(f"• **Weather Station**: `San Francisco EPW`")

    # Load Snapshot Data via Repository Layer
    data = controller.load_dashboard_data()
    df_raw: pd.DataFrame = data["df"]
    latest_record = data["latest_record"]
    previous_record = data.get("previous_record")
    status_info = data["status_info"]
    energy_analytics = data["energy_analytics"]
    comfort_analytics = data["comfort_analytics"]
    kpis = data["kpis"]
    snapshot = data.get("snapshot")

    # Title & Header
    st.markdown('<div style="background: linear-gradient(135deg, #38BDF8 0%, #818CF8 50%, #C084FC 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 2.2rem; font-weight: 800; margin-bottom: 4px;">⚡ Eco-Loop AI: Autonomous Building Operations</div>', unsafe_allow_html=True)
    st.markdown('<div style="color: #94A3B8; font-size: 0.95rem; font-weight: 500; margin-bottom: 16px;">Honeywell AI Systems • Continuous Closed-Loop Energy & Thermal Comfort Optimization (Module 7)</div>', unsafe_allow_html=True)
    st.divider()

    # ------------------------------------------------------------------------
    # NOTIFICATION CENTER ALERTS
    # ------------------------------------------------------------------------
    if snapshot and snapshot.notifications:
        for notif in snapshot.notifications:
            if notif.severity == "warning":
                st.warning(f"**{notif.title}** ({notif.timestamp}): {notif.message}")
            elif notif.severity == "error":
                st.error(f"**{notif.title}** ({notif.timestamp}): {notif.message}")
            elif notif.severity == "success":
                st.success(f"**{notif.title}** ({notif.timestamp}): {notif.message}")

    # ------------------------------------------------------------------------
    # IMP 7: PIPELINE VISUALIZATION
    # ------------------------------------------------------------------------
    UIComponents.render_pipeline_visualization(active_stage="Audit")
    st.divider()

    # ------------------------------------------------------------------------
    # SECTION 1 & IMP 5: SYSTEM STATUS & OVERVIEW
    # ------------------------------------------------------------------------
    UIComponents.render_system_status(status_info)
    st.divider()

    # ------------------------------------------------------------------------
    # IMP 10: INFRASTRUCTURE & RESOURCE HEALTH
    # ------------------------------------------------------------------------
    if snapshot:
        UIComponents.render_system_health_dashboard(snapshot.health_metrics)
        st.divider()

    # ------------------------------------------------------------------------
    # SECTION 2 & IMP 6: LIVE BUILDING TELEMETRY & STATUS PANEL
    # ------------------------------------------------------------------------
    UIComponents.render_live_metrics(latest_record)
    st.divider()

    # ------------------------------------------------------------------------
    # IMP 12: BASELINE COMPARISON PANEL
    # ------------------------------------------------------------------------
    UIComponents.render_baseline_comparison_panel(energy_analytics, comfort_analytics)
    st.divider()

    # ------------------------------------------------------------------------
    # SECTION 3: ENERGY ANALYTICS
    # ------------------------------------------------------------------------
    UIComponents.render_energy_analytics(energy_analytics)
    st.divider()

    # ------------------------------------------------------------------------
    # IMP 9: PLOTLY GAUGE WIDGETS
    # ------------------------------------------------------------------------
    st.markdown("<h3 style='color: #F8FAFC; font-weight: 700; margin-bottom: 16px;'>🎯 Section 4: Comfort, Load & Occupancy Gauges</h3>", unsafe_allow_html=True)
    g_col1, g_col2, g_col3 = st.columns(3)
    with g_col1:
        fig_pmv = ChartBuilder.create_pmv_gauge(comfort_analytics['current_pmv'])
        st.plotly_chart(fig_pmv, use_container_width=True)
    with g_col2:
        fig_eng = ChartBuilder.create_energy_gauge(energy_analytics['current_energy'], energy_analytics['baseline_energy'])
        st.plotly_chart(fig_eng, use_container_width=True)
    with g_col3:
        current_occ = snapshot.building_metrics.occupancy if snapshot else 0
        fig_occ = ChartBuilder.create_occupancy_gauge(current_occ, max_occ=10)
        st.plotly_chart(fig_occ, use_container_width=True)

    st.divider()

    # ------------------------------------------------------------------------
    # IMP 8: DECISION COMPARISON PANEL
    # ------------------------------------------------------------------------
    UIComponents.render_decision_comparison_panel(latest_record, previous_record)
    st.divider()

    # ------------------------------------------------------------------------
    # SECTION 5 & IMP 11: OPTIMIZATION TIMELINE
    # ------------------------------------------------------------------------
    st.markdown("<h3 style='color: #F8FAFC; font-weight: 700; margin-bottom: 16px;'>🔁 Section 5: Optimization Timeline & Cycle Progress</h3>", unsafe_allow_html=True)
    if not df_raw.empty:
        timeline_cols = st.columns(min(len(df_raw), 6))
        recent_cycles = df_raw.tail(6).reset_index()
        for idx, row in recent_cycles.iterrows():
            pmv_val = row['pmv_after']
            pmv_color = "#10B981" if -0.5 <= pmv_val <= 0.5 else "#F59E0B"
            sav_pct = row['energy_saving_pct']
            sav_color = "#10B981" if sav_pct > 0 else "#94A3B8"
            
            with timeline_cols[idx]:
                card_markup = f"""
                <div style="background: linear-gradient(135deg, rgba(30, 41, 59, 0.6) 0%, rgba(15, 23, 42, 0.8) 100%); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 12px; padding: 14px; text-align: center;">
                    <div style="font-size: 1.05rem; font-weight: 700; color: #F8FAFC; margin-bottom: 2px;">Cycle {int(row['cycle'])}</div>
                    <div style="font-size: 0.7rem; color: #38BDF8; font-weight: 600; text-transform: uppercase; margin-bottom: 10px;">Observe → Reason → Act</div>
                    <div style="display: flex; flex-direction: column; gap: 6px; align-items: center;">
                        <span style="background: rgba(16, 185, 129, 0.15); color: {sav_color}; border: 1px solid {sav_color}44; font-size: 0.72rem; padding: 3px 8px; border-radius: 12px; font-weight: 600; width: 100%;">
                            📉 Saved: {sav_pct:.1f}%
                        </span>
                        <span style="background: rgba(56, 189, 248, 0.15); color: {pmv_color}; border: 1px solid {pmv_color}44; font-size: 0.72rem; padding: 3px 8px; border-radius: 12px; font-weight: 600; width: 100%;">
                            🌡️ PMV: {pmv_val:.2f}
                        </span>
                    </div>
                </div>
                """
                st.markdown(textwrap.dedent(card_markup).strip(), unsafe_allow_html=True)
    else:
        st.info("No optimization cycle history recorded yet.")

    st.divider()

    # ------------------------------------------------------------------------
    # SECTION 6 & IMP 13: AI DECISION SUMMARY CARD
    # ------------------------------------------------------------------------
    UIComponents.render_ai_decision_panel(latest_record)
    st.divider()

    # ------------------------------------------------------------------------
    # SECTION 9: INTERACTIVE CHARTS
    # ------------------------------------------------------------------------
    st.markdown("<h3 style='color: #F8FAFC; font-weight: 700; margin-bottom: 16px;'>📈 Section 9: Interactive Performance Analytics</h3>", unsafe_allow_html=True)
    tab1, tab2, tab3, tab4 = st.tabs([
        "Energy vs Cycle",
        "Temperature Trends",
        "Thermal Comfort (PMV)",
        "Latency Breakdown",
    ])

    with tab1:
        st.plotly_chart(ChartBuilder.create_energy_chart(df_raw), use_container_width=True)
    with tab2:
        st.plotly_chart(ChartBuilder.create_temperature_chart(df_raw), use_container_width=True)
    with tab3:
        st.plotly_chart(ChartBuilder.create_pmv_trend_chart(df_raw), use_container_width=True)
    with tab4:
        st.plotly_chart(ChartBuilder.create_latency_chart(df_raw), use_container_width=True)

    st.divider()

    # ------------------------------------------------------------------------
    # SECTION 8, IMP 14 & IMP 19: ADVANCED FILTERING & EXPORT CENTER
    # ------------------------------------------------------------------------
    st.markdown("<h3 style='color: #F8FAFC; font-weight: 700; margin-bottom: 16px;'>📜 Section 8: Filterable Audit History & Export Center</h3>", unsafe_allow_html=True)

    if not df_raw.empty:
        # Advanced Filtering UI Controls
        f_col1, f_col2, f_col3, f_col4 = st.columns(4)
        with f_col1:
            search_query = st.text_input("🔍 Search plan or reasoning:", "")
        with f_col2:
            version_filter = st.selectbox("Active Version:", ["All"] + list(df_raw["active_idf_version"].unique()))
        with f_col3:
            comfort_filter = st.selectbox("Comfort Level:", ["All", "Comfortable", "Cool", "Warm"])
        with f_col4:
            min_saving = st.slider("Min Saving %:", 0.0, 50.0, 0.0, 5.0)

        filtered_df = AdvancedFilter.filter_dataframe(
            df_raw,
            idf_version=version_filter,
            comfort_level=comfort_filter,
            min_saving_pct=min_saving,
            search_query=search_query
        )

        st.dataframe(filtered_df, use_container_width=True)

        # Export Center UI
        st.markdown("<h4 style='color: #CBD5E1; font-size: 1.0rem; margin-top: 14px;'>📥 Export Center</h4>", unsafe_allow_html=True)
        ex_col1, ex_col2, ex_col3 = st.columns(3)
        with ex_col1:
            st.download_button(
                label="📊 Export Audit History (CSV)",
                data=ExportCenter.to_csv(filtered_df),
                file_name="eco_loop_audit_export.csv",
                mime="text/csv",
            )
        with ex_col2:
            st.download_button(
                label="📄 Export Raw Audit Logs (JSON)",
                data=ExportCenter.to_json(controller.service.repository.get_raw_records()),
                file_name="eco_loop_audit_log.json",
                mime="application/json",
            )
        with ex_col3:
            summary_markdown = ExportCenter.generate_summary_report(filtered_df, kpis)
            st.download_button(
                label="📝 Export Executive Report (MD)",
                data=summary_markdown.encode("utf-8"),
                file_name="eco_loop_executive_report.md",
                mime="text/markdown",
            )
    else:
        st.info("No audit logs loaded.")

    st.divider()

    # ------------------------------------------------------------------------
    # SECTION 10: FINAL KPI CARDS
    # ------------------------------------------------------------------------
    UIComponents.render_final_kpi_cards(kpis)


if __name__ == "__main__":
    main()

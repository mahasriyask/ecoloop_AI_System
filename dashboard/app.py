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
    page_title="EcoLoop AI | Autonomous Building Dashboard",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="collapsed",
)


def main():
    config = load_config()
    controller = DashboardController()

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

    current_status = status_info.get("status", "Standing By")
    is_active = current_status in ("Running", "Converged") or (latest_record is not None and not df_raw.empty)
    status_bg = "#10B981" if current_status == "Running" else "#38BDF8" if is_active else "#64748B"
    status_label = "LIVE OPERATIONAL" if is_active else "STANDING BY"

    # --- TOP GLASSMORPHISM HEADER ---
    st.markdown(
        f"""
        <div style="background: linear-gradient(135deg, rgba(30, 41, 59, 0.85) 0%, rgba(15, 23, 42, 0.95) 100%); backdrop-filter: blur(16px); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 16px; padding: 18px 24px; margin-bottom: 20px; display: flex; justify-content: space-between; align-items: center; box-shadow: 0 8px 32px rgba(0,0,0,0.3);">
            <div>
                <div style="display: flex; align-items: center; gap: 12px;">
                    <span style="font-size: 1.8rem;">⚡</span>
                    <span style="background: linear-gradient(135deg, #38BDF8 0%, #818CF8 50%, #C084FC 100%); -webkit-background-clip: text; -webkit-text-fill-color: transparent; font-size: 1.8rem; font-weight: 800; letter-spacing: -0.5px;">EcoLoop AI</span>
                    <span style="background: rgba(15, 23, 42, 0.6); color: {status_bg}; border: 1px solid {status_bg}66; font-size: 0.75rem; font-weight: 700; padding: 4px 10px; border-radius: 20px; letter-spacing: 0.5px;">● {status_label}</span>
                </div>
                <div style="color: #94A3B8; font-size: 0.88rem; margin-top: 4px; font-weight: 500;">Honeywell AI Systems • Autonomous Building Energy & Comfort Optimization Engine</div>
            </div>
            <div style="text-align: right; display: flex; gap: 12px; align-items: center;">
                <div style="background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); border-radius: 10px; padding: 8px 14px; text-align: center;">
                    <div style="font-size: 0.7rem; color: #94A3B8; text-transform: uppercase; font-weight: 600;">Total Saved</div>
                    <div style="font-size: 1.15rem; font-weight: 800; color: #10B981;">{energy_analytics.get('energy_saving_pct', 0.0):.1f}%</div>
                </div>
                <div style="background: rgba(255,255,255,0.04); border: 1px solid rgba(255,255,255,0.08); border-radius: 10px; padding: 8px 14px; text-align: center;">
                    <div style="font-size: 0.7rem; color: #94A3B8; text-transform: uppercase; font-weight: 600;">Total Cycles</div>
                    <div style="font-size: 1.15rem; font-weight: 800; color: #38BDF8;">{kpis.get('total_cycles', 0)}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # --- TOP NOTIFICATION BANNER ---
    if snapshot and snapshot.notifications:
        for notif in snapshot.notifications:
            if notif.severity in ("warning", "error"):
                st.warning(f"**{notif.title}**: {notif.message}")

    # --- MAIN TOP TABS ---
    tab_ops, tab_analytics, tab_audit, tab_settings = st.tabs([
        "⚡ Live Operations",
        "📈 Performance & Analytics",
        "📜 Audit Logs & Exports",
        "⚙️ Control & Settings",
    ])

    # =========================================================================
    # TAB 1: LIVE OPERATIONS (Primary View)
    # =========================================================================
    with tab_ops:
        # Top Metric Cards
        col1, col2, col3, col4, col5 = st.columns(5)

        indoor_t = snapshot.building_metrics.indoor_temperature if snapshot else 0.0
        outdoor_t = snapshot.building_metrics.outdoor_temperature if snapshot else 0.0
        curr_energy = energy_analytics["current_energy"]
        curr_pmv = comfort_analytics["current_pmv"]
        saved_pct = energy_analytics["energy_saving_pct"]

        with col1:
            st.markdown(UIComponents.render_card("Indoor Temp", f"{indoor_t:.1f} °C", "Target: 22–24°C"), unsafe_allow_html=True)
        with col2:
            st.markdown(UIComponents.render_card("Outdoor Temp", f"{outdoor_t:.1f} °C", "Ambient EPW Weather"), unsafe_allow_html=True)
        with col3:
            st.markdown(UIComponents.render_card("Energy Load", f"{curr_energy:.2f} kWh", f"Saved: <b style='color:#10B981;'>-{energy_analytics['energy_saved']:.2f} kWh</b>", color="#10B981"), unsafe_allow_html=True)
        with col4:
            st.markdown(UIComponents.render_card("Comfort (PMV)", f"{curr_pmv:.2f}", "Target: -0.5 to +0.5"), unsafe_allow_html=True)
        with col5:
            st.markdown(UIComponents.render_card("Energy Saved", f"{saved_pct:.1f}%", f"Peak: <b>{energy_analytics['best_saving_pct']:.1f}%</b>", color="#38BDF8"), unsafe_allow_html=True)

        st.markdown("<div style='height: 12px;'></div>", unsafe_allow_html=True)

        # Main 2-Column Split: Telemetry Gauges (Left) vs AI Decision Summary (Right)
        c_left, c_right = st.columns([1, 1.2])

        with c_left:
            st.markdown("<h4 style='color: #F8FAFC; font-weight: 700; margin-bottom: 12px;'>🎯 Real-Time Comfort & Energy Gauges</h4>", unsafe_allow_html=True)
            g1, g2 = st.columns(2)
            with g1:
                fig_pmv = ChartBuilder.create_pmv_gauge(curr_pmv)
                st.plotly_chart(fig_pmv, use_container_width=True)
            with g2:
                fig_eng = ChartBuilder.create_energy_gauge(curr_energy, energy_analytics["baseline_energy"])
                st.plotly_chart(fig_eng, use_container_width=True)

        with c_right:
            UIComponents.render_ai_decision_panel(latest_record)

        # Recent Optimization Timeline
        if not df_raw.empty:
            st.markdown("<h4 style='color: #F8FAFC; font-weight: 700; margin-top: 16px; margin-bottom: 12px;'>🔁 Optimization Cycle Progress</h4>", unsafe_allow_html=True)
            timeline_cols = st.columns(min(len(df_raw), 6))
            recent_cycles = df_raw.tail(6).reset_index()
            for idx, row in recent_cycles.iterrows():
                pmv_val = row["pmv_after"]
                pmv_color = "#10B981" if -0.5 <= pmv_val <= 0.5 else "#F59E0B"
                sav_pct = row["energy_saving_pct"]
                sav_color = "#10B981" if sav_pct > 0 else "#94A3B8"
                with timeline_cols[idx]:
                    card_markup = f"""
                    <div style="background: linear-gradient(135deg, rgba(30, 41, 59, 0.7) 0%, rgba(15, 23, 42, 0.85) 100%); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 12px; padding: 12px; text-align: center;">
                        <div style="font-size: 0.95rem; font-weight: 700; color: #F8FAFC;">Cycle {int(row['cycle'])}</div>
                        <div style="font-size: 0.68rem; color: #38BDF8; font-weight: 600; text-transform: uppercase; margin-bottom: 8px;">Observe → Act</div>
                        <div style="display: flex; flex-direction: column; gap: 4px;">
                            <span style="background: rgba(16, 185, 129, 0.12); color: {sav_color}; border: 1px solid {sav_color}33; font-size: 0.7rem; padding: 2px 6px; border-radius: 8px; font-weight: 600;">
                                Saved: {sav_pct:.1f}%
                            </span>
                            <span style="background: rgba(56, 189, 248, 0.12); color: {pmv_color}; border: 1px solid {pmv_color}33; font-size: 0.7rem; padding: 2px 6px; border-radius: 8px; font-weight: 600;">
                                PMV: {pmv_val:.2f}
                            </span>
                        </div>
                    </div>
                    """
                    st.markdown(textwrap.dedent(card_markup).strip(), unsafe_allow_html=True)

    # =========================================================================
    # TAB 2: PERFORMANCE & ANALYTICS
    # =========================================================================
    with tab_analytics:
        UIComponents.render_baseline_comparison_panel(energy_analytics, comfort_analytics)
        st.markdown("<div style='height: 16px;'></div>", unsafe_allow_html=True)

        st.markdown("<h4 style='color: #F8FAFC; font-weight: 700; margin-bottom: 12px;'>📈 Interactive Performance Analytics</h4>", unsafe_allow_html=True)
        ch_tab1, ch_tab2, ch_tab3, ch_tab4 = st.tabs([
            "Energy Consumption",
            "Temperature Trends",
            "Thermal Comfort (PMV)",
            "Execution Latency",
        ])
        with ch_tab1:
            st.plotly_chart(ChartBuilder.create_energy_chart(df_raw), use_container_width=True)
        with ch_tab2:
            st.plotly_chart(ChartBuilder.create_temperature_chart(df_raw), use_container_width=True)
        with ch_tab3:
            st.plotly_chart(ChartBuilder.create_pmv_trend_chart(df_raw), use_container_width=True)
        with ch_tab4:
            st.plotly_chart(ChartBuilder.create_latency_chart(df_raw), use_container_width=True)

    # =========================================================================
    # TAB 3: AUDIT LOGS & EXPORTS
    # =========================================================================
    with tab_audit:
        st.markdown("<h4 style='color: #F8FAFC; font-weight: 700; margin-bottom: 12px;'>📜 Filterable System Audit History</h4>", unsafe_allow_html=True)
        if not df_raw.empty:
            f1, f2, f3, f4 = st.columns(4)
            with f1:
                search_query = st.text_input("🔍 Search plan or reasoning:", "")
            with f2:
                version_filter = st.selectbox("IDF Version:", ["All"] + list(df_raw["active_idf_version"].unique()))
            with f3:
                comfort_filter = st.selectbox("Comfort Level:", ["All", "Comfortable", "Cool", "Warm"])
            with f4:
                min_saving = st.slider("Min Saving %:", 0.0, 50.0, 0.0, 5.0)

            filtered_df = AdvancedFilter.filter_dataframe(
                df_raw,
                idf_version=version_filter,
                comfort_level=comfort_filter,
                min_saving_pct=min_saving,
                search_query=search_query,
            )
            st.dataframe(filtered_df, use_container_width=True)

            st.markdown("<h5 style='color: #CBD5E1; margin-top: 14px;'>📥 Export Center</h5>", unsafe_allow_html=True)
            ex1, ex2, ex3 = st.columns(3)
            with ex1:
                st.download_button(
                    label="📊 Export Audit History (CSV)",
                    data=ExportCenter.to_csv(filtered_df),
                    file_name="ecoloop_audit_export.csv",
                    mime="text/csv",
                    use_container_width=True,
                )
            with ex2:
                st.download_button(
                    label="📄 Export Audit Logs (JSON)",
                    data=ExportCenter.to_json(controller.service.repository.get_raw_records()),
                    file_name="ecoloop_audit_log.json",
                    mime="application/json",
                    use_container_width=True,
                )
            with ex3:
                summary_md = ExportCenter.generate_summary_report(filtered_df, kpis)
                st.download_button(
                    label="📝 Export Executive Report (MD)",
                    data=summary_md.encode("utf-8"),
                    file_name="ecoloop_executive_report.md",
                    mime="text/markdown",
                    use_container_width=True,
                )
        else:
            st.info("No audit records available yet. Run `python main.py` to start closed-loop optimization.")

    # =========================================================================
    # TAB 4: CONTROL & SETTINGS
    # =========================================================================
    with tab_settings:
        st.markdown("<h4 style='color: #F8FAFC; font-weight: 700; margin-bottom: 12px;'>🎛️ Operations & System Architecture</h4>", unsafe_allow_html=True)
        set_col1, set_col2 = st.columns([1, 1])

        with set_col1:
            st.markdown("### ⚡ Trigger Actions")
            if st.button("▶️ Run 1 Optimization Cycle", use_container_width=True):
                with st.spinner("Running Autonomous Optimization Cycle..."):
                    import subprocess
                    res = subprocess.run([sys.executable, str(root_dir / "main.py")], capture_output=True, text=True, timeout=120)
                    st.success("Optimization cycle completed!")
                    st.rerun()

            if st.button("🗑️ Reset Audit Logs & History", use_container_width=True):
                import shutil, glob
                for f in glob.glob(str(config.paths.logs_dir / "*")):
                    try:
                        if Path(f).is_file():
                            Path(f).unlink()
                    except Exception:
                        pass
                st.success("Audit logs and cycles reset!")
                st.rerun()

            if st.button("🧹 Reset Modified IDF Models", use_container_width=True):
                import glob
                for f in glob.glob(str(config.paths.optimized_dir / "building_v*.idf*")):
                    try:
                        Path(f).unlink()
                    except Exception:
                        pass
                st.success("Modified IDF files cleaned!")
                st.rerun()

        with set_col2:
            st.markdown("### ⚙️ System Specifications")
            st.write(f"• **LLM Model**: `{config.llm.model}` (Llama 3.1 8B Instant)")
            st.write("• **Co-Simulator**: `EnergyPlus 26.1.0` (Native Execution)")
            st.write("• **Building Model**: `House-2FurnaceAC-SequentialLoad.idf`")
            st.write("• **Target Comfort Bounds**: `-0.5 <= PMV <= +0.5`")
            st.write("• **Refresh Mode**: Live 4s Auto-Refresh")


if __name__ == "__main__":
    main()

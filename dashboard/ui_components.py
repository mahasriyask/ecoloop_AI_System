"""UI Components module for Eco-Loop Dashboard.

Provides reusable Streamlit UI widgets, cards, and formatted display blocks.
"""

import textwrap
from typing import Any, Dict, Optional
import streamlit as st


class UIComponents:
    """Reusable UI component renderer for Streamlit layout with glassmorphism styling."""

    @staticmethod
    def render_card(title: str, value: str, subtext: str = "", badge: str = "", color: str = "#38BDF8") -> str:
        """Helper to render a sleek custom HTML metric card without text truncation."""
        badge_html = f'<span style="background: rgba(56, 189, 248, 0.15); color: {color}; border: 1px solid {color}44; font-size: 0.65rem; padding: 2px 6px; border-radius: 8px; font-weight: 700; white-space: nowrap; flex-shrink: 0;">{badge}</span>' if badge else ''
        subtext_html = f'<div style="font-size: 0.72rem; color: #94A3B8; margin-top: 4px; line-height: 1.2; font-weight: 500;">{subtext}</div>' if subtext else ''
        
        card_html = f'''<div style="background: linear-gradient(135deg, rgba(30, 41, 59, 0.75) 0%, rgba(15, 23, 42, 0.85) 100%); backdrop-filter: blur(12px); border: 1px solid rgba(255, 255, 255, 0.1); border-radius: 12px; padding: 14px 16px; margin-bottom: 12px; box-shadow: 0 4px 20px rgba(0, 0, 0, 0.25); min-height: 100px; display: flex; flex-direction: column; justify-content: space-between;"><div style="display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 6px; gap: 6px;"><span style="font-size: 0.75rem; font-weight: 700; color: #CBD5E1; text-transform: uppercase; letter-spacing: 0.5px; line-height: 1.2;">{title}</span>{badge_html}</div><div style="font-size: 1.25rem; font-weight: 800; color: #F8FAFC; letter-spacing: -0.5px; line-height: 1.2; word-break: break-word;">{value}</div>{subtext_html}</div>'''
        return textwrap.dedent(card_html).strip()

    @staticmethod
    def render_system_status(status_info: Dict[str, Any]) -> None:
        """Section 1: System Status rendering."""
        st.markdown("<h3 style='color: #F8FAFC; font-weight: 700; margin-bottom: 16px;'>🌐 Section 1: System Status & Infrastructure</h3>", unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)

        current_status = status_info.get("status", "Stopped")
        status_color = "#10B981" if current_status == "Running" else "#F59E0B" if current_status == "Converged" else "#EF4444"
        status_dot = f"<span style='display:inline-block; width:8px; height:8px; background:{status_color}; border-radius:50%; margin-right:6px; box-shadow:0 0 8px {status_color};'></span>"

        with col1:
            st.markdown(UIComponents.render_card("System Status", f"{status_dot}{current_status}", f"Current Cycle: <b>{status_info.get('current_cycle', 0)}</b>", color=status_color), unsafe_allow_html=True)

        with col2:
            st.markdown(UIComponents.render_card("LLM Reasoning Engine", status_info.get("model_name", "llama-3.1-8b-instant"), f"API Gateway: <b style='color:#10B981;'>{status_info.get('groq_status', 'Online')}</b>", badge="Groq LPUs"), unsafe_allow_html=True)

        with col3:
            st.markdown(UIComponents.render_card("Simulation Engine", "EnergyPlus 26.1", f"Physics Engine: <b style='color:#10B981;'>{status_info.get('energyplus_status', 'Ready')}</b>", badge="Co-Simulation"), unsafe_allow_html=True)

        with col4:
            st.markdown(UIComponents.render_card("Health Monitor", "Optimal", f"IDF Spec: <code>{status_info.get('active_idf', 'building.idf')}</code>", badge="Active"), unsafe_allow_html=True)

    @staticmethod
    def render_live_metrics(latest_record: Optional[Dict[str, Any]]) -> None:
        """Section 2: Live Building Metrics."""
        st.markdown("<h3 style='color: #F8FAFC; font-weight: 700; margin-bottom: 16px;'>⚡ Section 2: Real-Time Building Telemetry</h3>", unsafe_allow_html=True)
        if not latest_record:
            st.info("No active telemetry records. Run `python main.py` to start simulation.")
            return

        b_state = latest_record.get("building_state", {})
        metrics = latest_record.get("metrics", {})

        col1, col2, col3, col4, col5, col6 = st.columns(6)

        indoor_temp = b_state.get("indoor_temperature", 0.0)
        outdoor_temp = b_state.get("outdoor_temperature", 0.0)
        energy = metrics.get("energy_after", b_state.get("energy_consumption", 0.0))
        pmv = b_state.get("pmv", 0.0)
        occupancy = b_state.get("occupancy", 0.0)
        humidity = b_state.get("humidity", 0.0)

        with col1:
            st.markdown(UIComponents.render_card("Indoor Temp", f"{indoor_temp:.1f} °C", "Target: 20–24°C"), unsafe_allow_html=True)
        with col2:
            st.markdown(UIComponents.render_card("Outdoor Temp", f"{outdoor_temp:.1f} °C", "Ambient Weather"), unsafe_allow_html=True)
        with col3:
            st.markdown(UIComponents.render_card("Energy Use", f"{energy:.2f} kWh", "Current Load", color="#10B981"), unsafe_allow_html=True)
        with col4:
            st.markdown(UIComponents.render_card("PMV Index", f"{pmv:.2f}", "Target: -0.5 to +0.5"), unsafe_allow_html=True)
        with col5:
            st.markdown(UIComponents.render_card("Occupancy", f"{int(occupancy)}", "People Active"), unsafe_allow_html=True)
        with col6:
            st.markdown(UIComponents.render_card("Humidity", f"{humidity:.1f} %", "Relative Air"), unsafe_allow_html=True)

    @staticmethod
    def render_energy_analytics(analytics: Dict[str, float]) -> None:
        """Section 3: Energy Analytics."""
        st.markdown("<h3 style='color: #F8FAFC; font-weight: 700; margin-bottom: 16px;'>📊 Section 3: Energy Analytics</h3>", unsafe_allow_html=True)
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.markdown(UIComponents.render_card("Baseline Energy", f"{analytics['baseline_energy']} kWh", "Initial Unoptimized Load"), unsafe_allow_html=True)
        with col2:
            st.markdown(UIComponents.render_card("Current Energy", f"{analytics['current_energy']} kWh", f"Saved: <b style='color:#10B981;'>-{analytics['energy_saved']} kWh</b>", color="#10B981"), unsafe_allow_html=True)
        with col3:
            st.markdown(UIComponents.render_card("Energy Saved %", f"{analytics['energy_saving_pct']}%", "Overall Savings Ratio", badge="Total"), unsafe_allow_html=True)
        with col4:
            st.markdown(UIComponents.render_card("Best Cycle Saving", f"{analytics['best_saving_pct']}%", "Peak Optimization", color="#F59E0B"), unsafe_allow_html=True)

    @staticmethod
    def render_ai_decision_panel(latest_record: Optional[Dict[str, Any]]) -> None:
        """Section 6: AI Decision Panel."""
        st.markdown("<h3 style='color: #F8FAFC; font-weight: 700; margin-bottom: 16px;'>🤖 Section 6: AI Autonomous Reasoning & Decision Panel</h3>", unsafe_allow_html=True)
        if not latest_record:
            st.info("Waiting for first AI decision cycle...")
            return

        decision = latest_record.get("llm_decision", {})
        exec_plan = latest_record.get("execution_plan", {})
        actions = decision.get("actions", [])

        # Glassmorphic reasoning box
        reasoning_text = decision.get("reasoning", "No reasoning provided.")
        st.markdown(textwrap.dedent(f"""
        <div style="background: rgba(30, 41, 59, 0.5); border-left: 4px solid #38BDF8; border-radius: 8px; padding: 16px 20px; margin-bottom: 18px; color: #E2E8F0; font-size: 0.95rem; line-height: 1.6;">
            <strong style="color: #38BDF8; display: block; margin-bottom: 4px; font-size: 0.85rem; text-transform: uppercase; letter-spacing: 0.5px;">LLM Autonomous Reasoning Summary</strong>
            "{reasoning_text}"
        </div>
        """).strip(), unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown("<h4 style='color: #CBD5E1; font-size: 1.05rem; margin-bottom: 12px;'>🔧 Recommended Control Actions</h4>", unsafe_allow_html=True)
            if actions:
                for act in actions:
                    dev = act.get("device", "Unknown")
                    param = act.get("parameter", "setpoint")
                    val = act.get("value", "N/A")
                    st.markdown(textwrap.dedent(f"""
                    <div style="background: rgba(15, 23, 42, 0.6); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 8px; padding: 10px 14px; margin-bottom: 8px; display: flex; align-items: center; gap: 10px;">
                        <span style="font-size: 1.2rem;">🎛️</span>
                        <div>
                            <span style="font-weight: 600; color: #F8FAFC;">{dev}</span>
                            <span style="color: #94A3B8; font-size: 0.85rem; margin: 0 6px;">→</span>
                            <span style="color: #38BDF8; font-size: 0.9rem; font-weight: 500;">Set {param} to <b>{val}</b></span>
                        </div>
                    </div>
                    """).strip(), unsafe_allow_html=True)
            else:
                st.write("No actions required for this cycle.")

        with col2:
            st.markdown("<h4 style='color: #CBD5E1; font-size: 1.05rem; margin-bottom: 12px;'>🎯 Decision Metadata & Quality</h4>", unsafe_allow_html=True)
            st.markdown(textwrap.dedent(f"""
            <div style="background: rgba(15, 23, 42, 0.6); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 8px; padding: 14px; display: flex; flex-direction: column; gap: 8px;">
                <div style="display:flex; justify-content:space-between;"><span style="color:#94A3B8;">Confidence Score:</span><strong style="color:#10B981;">{int(decision.get('confidence', 0.95) * 100)}%</strong></div>
                <div style="display:flex; justify-content:space-between;"><span style="color:#94A3B8;">Estimated Saving (LLM):</span><strong style="color:#38BDF8;">{decision.get('estimated_energy_saving', 0.0)}%</strong></div>
                <div style="display:flex; justify-content:space-between;"><span style="color:#94A3B8;">Comfort Impact Level:</span><strong style="color:#F59E0B;">{decision.get('comfort_impact', 'Low')}</strong></div>
                <div style="display:flex; justify-content:space-between;"><span style="color:#94A3B8;">Execution Plan ID:</span><code style="color:#CBD5E1;">{exec_plan.get('plan_id', 'N/A')[:8]}...</code></div>
            </div>
            """).strip(), unsafe_allow_html=True)

    @staticmethod
    def render_final_kpi_cards(kpis: Dict[str, Any]) -> None:
        """Section 10: Final KPI Cards."""
        st.markdown("<h3 style='color: #F8FAFC; font-weight: 700; margin-bottom: 16px;'>🏆 Section 10: System Execution KPI Metrics</h3>", unsafe_allow_html=True)

        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            st.markdown(UIComponents.render_card("Total Cycles", str(kpis["total_cycles"]), "Execution Runs", badge="Closed Loop"), unsafe_allow_html=True)
        with col2:
            st.markdown(UIComponents.render_card("Total Runtime", f"{kpis['total_runtime_s']} s", "Cumulative Pipeline Time"), unsafe_allow_html=True)
        with col3:
            st.markdown(UIComponents.render_card("Avg Decision Latency", f"{kpis['avg_decision_time_ms']} ms", "Llama 3.1 Inference Time"), unsafe_allow_html=True)
        with col4:
            st.markdown(UIComponents.render_card("Avg Sim Time", f"{kpis['avg_simulation_time_ms']} ms", "EnergyPlus Runtime"), unsafe_allow_html=True)
        with col5:
            st.markdown(UIComponents.render_card("Total Saved", f"{kpis['total_energy_saved_kwh']} kWh", "Cumulative Savings", color="#10B981", badge="Net Gain"), unsafe_allow_html=True)

    @staticmethod
    def render_pipeline_visualization(active_stage: str = "Audit") -> None:
        """Improvement 7: Pipeline Flow Stage Visualization."""
        stages = ["Observe", "Parse", "Reason", "Validate", "Plan", "Execute", "Simulate", "Evaluate", "Audit"]
        st.markdown("<h3 style='color: #F8FAFC; font-weight: 700; margin-bottom: 14px;'>🔀 Autonomous Pipeline Flow Execution</h3>", unsafe_allow_html=True)

        stage_htmls = []
        for s in stages:
            is_active = s == active_stage
            bg = "rgba(56, 189, 248, 0.25)" if is_active else "rgba(30, 41, 59, 0.6)"
            border = "#38BDF8" if is_active else "rgba(255, 255, 255, 0.1)"
            color = "#F8FAFC" if is_active else "#94A3B8"
            glow = "box-shadow: 0 0 12px rgba(56, 189, 248, 0.4);" if is_active else ""
            
            stage_htmls.append(f'<div style="background:{bg}; border: 1px solid {border}; color:{color}; padding:6px 12px; border-radius:8px; font-weight:700; font-size:0.78rem; text-align:center; flex:1; {glow}">{s}</div>')

        flow_html = f'<div style="display: flex; gap: 6px; align-items: center; justify-content: space-between; overflow-x: auto; padding: 4px 0;">' + '<span style="color:#475569; font-weight:bold;">→</span>'.join(stage_htmls) + '</div>'
        st.markdown(textwrap.dedent(flow_html).strip(), unsafe_allow_html=True)

    @staticmethod
    def render_decision_comparison_panel(current: Optional[Dict[str, Any]], previous: Optional[Dict[str, Any]]) -> None:
        """Improvement 8: Decision Comparison Panel."""
        st.markdown("<h3 style='color: #F8FAFC; font-weight: 700; margin-bottom: 14px;'>🔄 Cycle-over-Cycle Decision Comparison</h3>", unsafe_allow_html=True)
        col1, col2 = st.columns(2)

        prev_dec = previous.get("llm_decision", {}) if previous else {}
        curr_dec = current.get("llm_decision", {}) if current else {}

        with col1:
            st.markdown(textwrap.dedent(f"""
            <div style="background: rgba(30, 41, 59, 0.5); border: 1px solid rgba(255, 255, 255, 0.08); border-radius: 10px; padding: 14px;">
                <span style="color:#94A3B8; font-size:0.75rem; font-weight:700; text-transform:uppercase;">Previous Cycle Decision</span>
                <div style="color:#F8FAFC; font-weight:600; font-size:0.95rem; margin:6px 0;">"{prev_dec.get('reasoning', 'No previous record')}"</div>
                <div style="color:#38BDF8; font-size:0.8rem;">Confidence: <b>{int(prev_dec.get('confidence',0)*100)}%</b> | Estimated Saving: <b>{prev_dec.get('estimated_energy_saving',0)}%</b></div>
            </div>
            """).strip(), unsafe_allow_html=True)

        with col2:
            st.markdown(textwrap.dedent(f"""
            <div style="background: rgba(30, 41, 59, 0.7); border: 1px solid #38BDF8; border-radius: 10px; padding: 14px; box-shadow: 0 0 15px rgba(56, 189, 248, 0.15);">
                <span style="color:#38BDF8; font-size:0.75rem; font-weight:700; text-transform:uppercase;">Current Cycle Decision</span>
                <div style="color:#F8FAFC; font-weight:600; font-size:0.95rem; margin:6px 0;">"{curr_dec.get('reasoning', 'No active decision')}"</div>
                <div style="color:#10B981; font-size:0.8rem;">Confidence: <b>{int(curr_dec.get('confidence',0)*100)}%</b> | Estimated Saving: <b>{curr_dec.get('estimated_energy_saving',0)}%</b></div>
            </div>
            """).strip(), unsafe_allow_html=True)

    @staticmethod
    def render_system_health_dashboard(health_metrics: Any) -> None:
        """Improvement 10: System Infrastructure & Resource Health."""
        st.markdown("<h3 style='color: #F8FAFC; font-weight: 700; margin-bottom: 14px;'>🖥️ Infrastructure & Subsystem Health Dashboard</h3>", unsafe_allow_html=True)
        col1, col2, col3, col4, col5 = st.columns(5)

        with col1:
            st.markdown(UIComponents.render_card("Host System CPU", f"{health_metrics.cpu_usage_pct:.1f}%", "Process Load", color="#10B981" if health_metrics.cpu_usage_pct < 80 else "#EF4444"), unsafe_allow_html=True)
        with col2:
            st.markdown(UIComponents.render_card("Host RAM Usage", f"{health_metrics.ram_usage_pct:.1f}%", "Memory Allocated", color="#10B981" if health_metrics.ram_usage_pct < 85 else "#F59E0B"), unsafe_allow_html=True)
        with col3:
            st.markdown(UIComponents.render_card("Disk Space", f"{health_metrics.disk_usage_pct:.1f}%", "Storage Capacity"), unsafe_allow_html=True)
        with col4:
            st.markdown(UIComponents.render_card("Groq LPU Gateway", health_metrics.groq_api_status, "Llama 3.1 Inference", color="#10B981", badge="Online"), unsafe_allow_html=True)
        with col5:
            st.markdown(UIComponents.render_card("Simulation Queue", health_metrics.sim_queue_status, "EnergyPlus 26.1 Queue", color="#10B981", badge="Ready"), unsafe_allow_html=True)

    @staticmethod
    def render_baseline_comparison_panel(analytics: Dict[str, float], comfort: Dict[str, Any]) -> None:
        """Improvement 12: Baseline Comparison Panel."""
        st.markdown("<h3 style='color: #F8FAFC; font-weight: 700; margin-bottom: 14px;'>⚖️ Baseline vs Optimized State Comparison</h3>", unsafe_allow_html=True)
        col1, col2, col3 = st.columns(3)

        base_e = analytics.get("baseline_energy", 0.0)
        curr_e = analytics.get("current_energy", 0.0)
        saved_e = analytics.get("energy_saved", 0.0)
        sav_pct = analytics.get("energy_saving_pct", 0.0)

        with col1:
            st.markdown(UIComponents.render_card("Energy Reduction", f"-{saved_e:.2f} kWh", f"Baseline: {base_e:.2f} kWh → Current: {curr_e:.2f} kWh", color="#10B981", badge=f"{sav_pct:.1f}% Saved"), unsafe_allow_html=True)
        with col2:
            st.markdown(UIComponents.render_card("Thermal Comfort Delta", f"PMV {comfort.get('current_pmv', 0.0):.2f}", f"Target Zone: {comfort.get('comfort_zone', '-0.5 to +0.5')}", color="#38BDF8", badge=comfort.get("comfort_status", "Optimal")), unsafe_allow_html=True)
        with col3:
            st.markdown(UIComponents.render_card("Comfort Satisfaction", f"{comfort.get('comfort_score', 100)} / 100", "Fanger Thermal Comfort Index", color="#10B981", badge="Verified"), unsafe_allow_html=True)



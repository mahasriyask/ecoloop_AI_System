"""Theme Manager module for Eco-Loop Dashboard.

Supports switching between Dark Theme, Light Theme, and Honeywell Professional Theme
with consistent typography, spacing, and responsive layout styling.
"""

from typing import Dict
import streamlit as st


class ThemeManager:
    """Provides theme CSS injection and palette tokens for Streamlit layout."""

    THEMES: Dict[str, Dict[str, str]] = {
        "Honeywell Dark": {
            "bg": "radial-gradient(circle at 50% 0%, #0F172A 0%, #020617 100%)",
            "sidebar_bg": "#090D16",
            "card_bg": "linear-gradient(135deg, rgba(30, 41, 59, 0.75) 0%, rgba(15, 23, 42, 0.85) 100%)",
            "text": "#F8FAFC",
            "subtext": "#94A3B8",
            "accent": "#38BDF8",
            "border": "rgba(255, 255, 255, 0.1)",
        },
        "Honeywell Professional": {
            "bg": "radial-gradient(circle at 50% 0%, #0A192F 0%, #020C1B 100%)",
            "sidebar_bg": "#020C1B",
            "card_bg": "linear-gradient(135deg, rgba(16, 42, 77, 0.75) 0%, rgba(10, 25, 47, 0.85) 100%)",
            "text": "#E6F1FF",
            "subtext": "#8892B0",
            "accent": "#64FFDA",
            "border": "rgba(100, 255, 218, 0.15)",
        },
        "Light Executive": {
            "bg": "#F8FAFC",
            "sidebar_bg": "#F1F5F9",
            "card_bg": "#FFFFFF",
            "text": "#0F172A",
            "subtext": "#64748B",
            "accent": "#0284C7",
            "border": "rgba(0, 0, 0, 0.08)",
        },
    }

    @classmethod
    def apply_theme(cls, theme_name: str = "Honeywell Dark") -> None:
        """Injects selected theme CSS rules into the Streamlit app DOM."""
        t = cls.THEMES.get(theme_name, cls.THEMES["Honeywell Dark"])

        st.markdown(
            f"""
            <style>
            @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

            html, body, [class*="css"] {{
                font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, sans-serif !important;
            }}

            .stApp, header[data-testid="stHeader"], [data-testid="stToolbar"] {{
                background: {t["bg"]} !important;
                color: {t["text"]} !important;
            }}

            section[data-testid="stSidebar"] {{
                background-color: {t["sidebar_bg"]} !important;
                border-right: 1px solid {t["border"]} !important;
            }}

            section[data-testid="stSidebar"] * {{
                color: {t["text"]} !important;
            }}

            .stDivider {{
                border-color: {t["border"]} !important;
                margin: 20px 0 !important;
            }}

            .theme-card {{
                background: {t["card_bg"]};
                backdrop-filter: blur(12px);
                border: 1px solid {t["border"]};
                border-radius: 12px;
                padding: 14px 16px;
                margin-bottom: 12px;
                box-shadow: 0 4px 20px rgba(0, 0, 0, 0.2);
            }}
            </style>
            """,
            unsafe_allow_html=True,
        )

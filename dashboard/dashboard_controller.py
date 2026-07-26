"""Dashboard Controller module for Eco-Loop.

Acts as the controller between Streamlit app views and DashboardService.
"""

from typing import Any, Dict
from dashboard.dashboard_service import DashboardService


class DashboardController:
    """Controls data flow and layout requests for the Streamlit presentation layer."""

    def __init__(self, service: DashboardService = None):
        self.service = service or DashboardService()

    def load_dashboard_data(self) -> Dict[str, Any]:
        """Loads and returns formatted data payloads for UI rendering."""
        return self.service.get_full_state()

"""Health Monitor for Eco-Loop Building Agents.

Lightweight monitoring of subsystem health, queue depth, and basic latency metrics.
"""

import logging
import psutil
from typing import Dict, Any

from controller.simulation_queue import SimulationQueue

logger = logging.getLogger(__name__)


class HealthMonitor:
    """Monitors system resources, queue status, and general subsystem health."""

    def __init__(self, sim_queue: SimulationQueue):
        self.sim_queue = sim_queue

    def check_health(self) -> Dict[str, Any]:
        """Returns a diagnostic snapshot of the system health."""
        cpu_usage = psutil.cpu_percent(interval=0.1)
        ram = psutil.virtual_memory()
        
        status = "Healthy"
        if cpu_usage > 90.0 or ram.percent > 90.0:
            status = "Degraded (Resource Constraint)"
        if self.sim_queue.queue_depth > (self.sim_queue._queue.maxsize * 0.8):
            status = "Degraded (Queue Backlog)"

        health_data = {
            "status": status,
            "cpu_usage_percent": cpu_usage,
            "ram_usage_percent": ram.percent,
            "simulation_queue_depth": self.sim_queue.queue_depth,
            "active_workers": len(self.sim_queue._workers)
        }
        
        if status != "Healthy":
            logger.warning("HealthMonitor: System degraded - %s", health_data)
            
        return health_data

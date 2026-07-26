"""Dashboard Cache module for Eco-Loop Building Agents.

Implements intelligent in-memory caching for audit data, computed metrics,
and generated Plotly charts. Automatically invalidates cached results only
when the underlying audit log file modification timestamp (mtime) changes.
"""

import logging
from pathlib import Path
from typing import Any, Callable, Dict, Optional
import pandas as pd

from config import load_config

logger = logging.getLogger(__name__)


class DashboardCache:
    """Manages intelligent mtime-based caching for dashboard queries and charts."""

    def __init__(self, json_path: Optional[Path] = None):
        config = load_config()
        self.json_path = Path(json_path or (config.paths.logs_dir / "audit_log.json"))
        self._last_mtime: float = -1.0
        self._cache: Dict[str, Any] = {}

    def get_log_mtime(self) -> float:
        """Returns the modification timestamp of the audit log file."""
        if not self.json_path.exists():
            return 0.0
        try:
            return self.json_path.stat().st_mtime
        except OSError:
            return 0.0

    def is_cache_valid(self) -> bool:
        """Checks if current in-memory cache is up to date with disk state."""
        current_mtime = self.get_log_mtime()
        return self._last_mtime > 0 and current_mtime == self._last_mtime

    def get_or_compute(self, cache_key: str, compute_fn: Callable[[], Any]) -> Any:
        """Retrieves cached value for key or computes and caches if invalidated."""
        current_mtime = self.get_log_mtime()

        if current_mtime != self._last_mtime or cache_key not in self._cache:
            if current_mtime != self._last_mtime:
                logger.info("Audit log mtime changed (%.2f -> %.2f). Invalidation triggered.", self._last_mtime, current_mtime)
                self._cache.clear()
                self._last_mtime = current_mtime

            logger.debug("Computing cached entry for key '%s'", cache_key)
            self._cache[cache_key] = compute_fn()

        return self._cache[cache_key]

    def clear(self) -> None:
        """Forces immediate cache invalidation."""
        self._cache.clear()
        self._last_mtime = -1.0

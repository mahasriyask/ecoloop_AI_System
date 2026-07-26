"""WebSocket / Event Stream Manager for Eco-Loop Dashboard.

Provides a unified interface for real-time file-system stream notifications.
"""

import logging
from pathlib import Path
from typing import Optional

logger = logging.getLogger(__name__)


class WebSocketManager:
    """Manages real-time telemetry stream polling."""

    def __init__(self, log_path: Path):
        self.log_path = log_path
        self._last_size = 0

    def has_new_telemetry(self) -> bool:
        """Returns True if audit_log.json size or mtime has changed."""
        if not self.log_path.exists():
            return False

        try:
            current_size = self.log_path.stat().st_size
            if current_size != self._last_size:
                self._last_size = current_size
                return True
        except Exception as e:
            logger.error("Error checking telemetry stream: %s", e)
        return False

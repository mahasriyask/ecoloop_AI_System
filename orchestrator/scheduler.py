"""Scheduler for Eco-Loop Orchestrator.

Handles timing and sleep intervals for continuous execution loops.
Thread-safe and interruptible.
"""

import logging
import threading
import time

logger = logging.getLogger(__name__)


class Scheduler:
    """Thread-safe interval scheduler for optimization loops."""

    def __init__(self):
        self._stop_event = threading.Event()

    def sleep(self, seconds: float) -> bool:
        """Interruptible sleep. Returns True if completed naturally, False if interrupted."""
        if seconds <= 0:
            return not self._stop_event.is_set()
            
        logger.info("Scheduler: Waiting %.1f seconds until next cycle...", seconds)
        # We use Event.wait() which returns True if the flag is set (interrupted)
        # So we return NOT wait()
        is_interrupted = self._stop_event.wait(timeout=seconds)
        return not is_interrupted

    def interrupt(self) -> None:
        """Interrupts any current sleep immediately."""
        logger.info("Scheduler: Interrupted.")
        self._stop_event.set()

    def reset(self) -> None:
        """Resets the interrupt event for a new run."""
        self._stop_event.clear()

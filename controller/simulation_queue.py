"""Simulation Queue for Eco-Loop Building Agents.

Manages concurrency limits for EnergyPlus simulations to prevent file corruption
and deadlocks. Provides lifecycle methods for the execution threads.
"""

import logging
import queue
import threading
import time
from typing import Callable, Any

logger = logging.getLogger(__name__)


class SimulationQueue:
    """Thread-safe queue for managing sequential execution of EnergyPlus runs."""

    def __init__(self, max_workers: int = 1, max_queue_size: int = 50):
        self.max_workers = max_workers
        self._queue: queue.Queue = queue.Queue(maxsize=max_queue_size)
        self._workers: list[threading.Thread] = []
        self._stop_event = threading.Event()
        self._is_running = False

    def start(self):
        """Starts the worker threads."""
        if self._is_running:
            return
        
        self._stop_event.clear()
        self._is_running = True
        
        for i in range(self.max_workers):
            t = threading.Thread(target=self._worker_loop, name=f"SimWorker-{i}", daemon=True)
            t.start()
            self._workers.append(t)
            
        logger.info("SimulationQueue started with %d workers.", self.max_workers)

    def stop(self):
        """Stops the worker threads safely."""
        self._stop_event.set()
        self._is_running = False
        
        for t in self._workers:
            t.join(timeout=2.0)
            
        self._workers.clear()
        logger.info("SimulationQueue stopped.")

    def enqueue(self, task: Callable[[], Any], timeout: float = 5.0) -> bool:
        """Enqueues a simulation task. Returns False if queue is full."""
        try:
            self._queue.put(task, timeout=timeout)
            logger.debug("Task enqueued. Current depth: %d", self.queue_depth)
            return True
        except queue.Full:
            logger.error("SimulationQueue is full. Dropping task.")
            return False

    @property
    def queue_depth(self) -> int:
        """Returns the current number of tasks in the queue."""
        return self._queue.qsize()

    def _worker_loop(self):
        while not self._stop_event.is_set():
            try:
                task = self._queue.get(timeout=1.0)
                try:
                    logger.debug("Worker starting simulation task...")
                    task()
                except Exception as e:
                    logger.exception("Error executing simulation task: %s", e)
                finally:
                    self._queue.task_done()
            except queue.Empty:
                continue

"""Autonomous Orchestrator facade for Eco-Loop Building Agents.

Coordinates initialization, the main continuous loop, failure handling,
and graceful shutdown logic for the entire system.
"""

import logging
import traceback
from typing import Optional

from audit.decision_audit_logger import DecisionAuditLogger
from config.settings import OrchestratorConfig
from controller.building_controller import BuildingController
from llm.reasoning_engine import ReasoningEngine
from simulator.parser import SimulationOutputParser

from orchestrator.convergence_monitor import ConvergenceMonitor, ConvergenceStatus
from orchestrator.learning_state import LearningState
from orchestrator.optimization_cycle import OptimizationCycle
from orchestrator.scheduler import Scheduler
from orchestrator.stopping_conditions import StoppingConditions

logger = logging.getLogger(__name__)


class AutonomousOrchestrator:
    """The central brain coordinating autonomous closed-loop optimization."""

    def __init__(self, config: OrchestratorConfig):
        self.config = config
        self.state = LearningState()
        self.scheduler = Scheduler()
        self._is_running = False
        
        self.cycle_runner: Optional[OptimizationCycle] = None

    def initialize(
        self,
        controller: BuildingController,
        reasoner: ReasoningEngine,
        parser: SimulationOutputParser,
        audit_logger: DecisionAuditLogger,
    ) -> None:
        """Initializes the orchestrator with dependency-injected subsystems."""
        self.cycle_runner = OptimizationCycle(
            controller=controller,
            reasoner=reasoner,
            parser=parser,
            logger=audit_logger
        )
        logger.info("AutonomousOrchestrator initialized successfully.")

    def run_cycle(self) -> bool:
        """Executes a single cycle. Returns True if loop should continue, False to stop."""
        if not self.cycle_runner:
            logger.error("Orchestrator not initialized. Cannot run cycle.")
            return False

        # Pre-check stopping conditions
        stop_reason = StoppingConditions.should_stop(self.state, self.config)
        if stop_reason:
            self._log_stop_reason(stop_reason)
            return False

        try:
            # Execute
            metrics, report = self.cycle_runner.run(self.state)
            
            if metrics.rollback_status == "Successful":
                # A simulation failure occurred, but the controller rolled it back safely
                logger.warning("Simulation failure detected, but successfully rolled back.")
                self.state.record_failure()
            else:
                self.state.record_success(metrics=metrics, plan=None) # We log plan natively in audit

            # Check convergence
            status = ConvergenceMonitor.check_convergence(report, self.state, self.config)
            if status == ConvergenceStatus.STOP:
                logger.info("Orchestrator stopping due to Convergence.")
                return False
                
            # Post-check stopping conditions (e.g. comfort degradation)
            stop_reason = StoppingConditions.should_stop(self.state, self.config, report)
            if stop_reason:
                self._log_stop_reason(stop_reason)
                return False

        except Exception as e:
            logger.error("Critical failure during optimization cycle: %s\n%s", e, traceback.format_exc())
            self.state.record_failure()
            # If recent failures exceed limit, it will be caught at start of next cycle

        return True

    def start(self, continuous: bool = True) -> None:
        """Starts the autonomous execution loop."""
        logger.info("Starting AutonomousOrchestrator (continuous=%s)", continuous)
        self._is_running = True
        self.scheduler.reset()
        
        try:
            while self._is_running:
                should_continue = self.run_cycle()
                
                if not should_continue or not continuous:
                    break
                    
                # Sleep interval
                if not self.scheduler.sleep(self.config.cycle_interval_seconds):
                    logger.info("Orchestrator loop interrupted.")
                    break
                    
        except KeyboardInterrupt:
            logger.info("Received KeyboardInterrupt. Shutting down gracefully...")
            self.shutdown()
        finally:
            self._is_running = False
            self.stop()

    def stop(self) -> None:
        """Stops the orchestrator loop safely."""
        self._is_running = False
        self.scheduler.interrupt()
        logger.info("AutonomousOrchestrator stopped.")

    def shutdown(self) -> None:
        """Cleans up resources and shuts down subsystems."""
        self.stop()
        if self.cycle_runner and hasattr(self.cycle_runner.controller, 'sim_queue'):
            self.cycle_runner.controller.sim_queue.stop()
        logger.info("AutonomousOrchestrator shutdown complete.")

    def reset(self) -> None:
        """Resets orchestrator state, clears learning memory, clears audit logs, and restores baseline IDF."""
        self.stop()
        self.state.reset()
        if self.audit_logger:
            self.audit_logger.clear()
        if self.cycle_runner and hasattr(self.cycle_runner, 'controller'):
            self.cycle_runner.controller.idf_editor.reset()
        logger.info("AutonomousOrchestrator reset complete (Cycles=0, memory cleared).")

    def _log_stop_reason(self, reason) -> None:
        lvl = logging.ERROR if reason.is_error else logging.INFO
        logger.log(lvl, "Orchestrator stopped: %s", reason.reason)

"""End-to-End Autonomous Run Script for Eco-Loop Building Agents.

Runs the complete closed-loop autonomous system (Module 6) locally.
"""

import logging
import sys
from config import load_config
from audit.decision_audit_logger import DecisionAuditLogger
from controller.building_controller import BuildingController
from llm.reasoning_engine import ReasoningEngine
from simulator.parser import SimulationOutputParser
from orchestrator.autonomous_orchestrator import AutonomousOrchestrator

logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

def main():
    print("=" * 70)
    print("  ECO-LOOP AUTONOMOUS CLOSED-LOOP ORCHESTRATOR (MODULE 6)")
    print("=" * 70)

    # 1. Load config
    config = load_config()
    
    # We will set a low max cycles limit for this demonstration
    # Normally this is loaded from settings, but we force it for a quick test
    # so we don't run 10 energyplus simulations back to back.
    # config.orchestrator.max_cycles is immutable (dataclass frozen) 
    # so we'll just let it run. We can stop it manually via KeyboardInterrupt if needed.
    
    print("\n[1] Initializing Subsystems...")
    controller = BuildingController()
    reasoner = ReasoningEngine()
    parser = SimulationOutputParser()
    audit_logger = DecisionAuditLogger()
    
    print("\n[2] Initializing Autonomous Orchestrator...")
    orchestrator = AutonomousOrchestrator(config.orchestrator)
    orchestrator.initialize(controller, reasoner, parser, audit_logger)
    
    print("\n[3] STARTING AUTONOMOUS OPTIMIZATION LOOP...")
    print("Press Ctrl+C to gracefully shutdown at any time.\n")
    
    # Run it! (continuous=True)
    try:
        orchestrator.start(continuous=True)
    except KeyboardInterrupt:
        pass
        
    print("\n" + "=" * 70)
    print(f"  OPTIMIZATION COMPLETE.")
    print(f"  Total Cycles Run: {orchestrator.state.cycle_count}")
    print(f"  Total Runtime: {orchestrator.state.total_runtime_ms / 1000.0:.2f} seconds")
    print(f"  Audit Logs available in: {config.paths.logs_dir}")
    print("=" * 70)
    sys.exit(0)

if __name__ == "__main__":
    main()

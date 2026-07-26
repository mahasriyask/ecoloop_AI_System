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
from simulator.simulation_manager import SimulationManager
from orchestrator.autonomous_orchestrator import AutonomousOrchestrator

logging.basicConfig(level=logging.WARNING, format="%(levelname)s - %(message)s")
logger = logging.getLogger(__name__)

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

def main():
    print("=" * 70)
    print("  ⚡ ECO-LOOP AUTONOMOUS BUILDING ENERGY OPTIMIZATION ENGINE")
    print("======================================================================")
    print("  Engine: EnergyPlus 26.1  |  AI Model: Llama 3.1 8B  |  Target: PMV ±0.5")
    print("======================================================================\n")

    config = load_config()
    
    print("[1] Running Initial Baseline Simulation...")
    from simulator.energyplus_runner import EnergyPlusRunner
    runner = EnergyPlusRunner(config.simulation.energyplus_path)
    runner.run(config.paths.baseline_dir / "building.idf", config.paths.baseline_dir / "weather.epw", config.paths.outputs_dir)

    controller = BuildingController()
    reasoner = ReasoningEngine()
    parser = SimulationOutputParser()
    audit_logger = DecisionAuditLogger()
    
    print("[2] Initializing Autonomous Orchestrator...")
    orchestrator = AutonomousOrchestrator(config.orchestrator)
    orchestrator.initialize(controller, reasoner, parser, audit_logger)
    
    print("\n[3] STARTING AUTONOMOUS CLOSED-LOOP OPTIMIZATION...")
    print("----------------------------------------------------------------------")
    
    try:
        orchestrator.start(continuous=True)
    except KeyboardInterrupt:
        pass
        
    print("\n" + "=" * 70)
    print("  ✅ OPTIMIZATION COMPLETE")
    print(f"  Total Cycles Run : {orchestrator.state.cycle_count}")
    print(f"  Total Runtime    : {orchestrator.state.total_runtime_ms / 1000.0:.2f} seconds")
    print(f"  Audit Logs Saved : {config.paths.logs_dir}")
    print("=" * 70)
    sys.exit(0)

if __name__ == "__main__":
    main()

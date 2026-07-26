import json
import logging
from controller.building_controller import BuildingController
from controller.execution_planner import ExecutionPlanner
from audit.decision_audit_logger import DecisionAuditLogger
from simulator.building_state import BuildingState
from llm.models import Action, LLMDecision

# Setup basic logging to see what the controller is doing
logging.basicConfig(level=logging.INFO, format="%(levelname)s - %(message)s")

def main():
    print("=" * 60)
    print("  MANUAL TEST: MCP Building Controller & IDF Editor")
    print("=" * 60)

    # 1. We mock an LLMDecision that the Groq AI would normally output
    mock_decision = LLMDecision(
        reasoning="The building is too warm. I will set the AC to 23°C and turn off the lights.",
        confidence=0.95,
        priority="high",
        estimated_energy_saving=8.5,
        comfort_impact="Low",
        actions=[
            Action(device="AC", parameter="setpoint", value=23.0),
            Action(device="Lighting", parameter="state", value="OFF")
        ]
    )
    
    print(f"\n[1] Mock LLM Decision Received:")
    print(json.dumps(mock_decision.to_dict(), indent=2))

    # 2. Mock Current Building State
    print("\n[2] Mocking Building State...")
    state = BuildingState(indoor_temperature=26.5, pmv=0.7, energy_consumption=850.0, occupancy=5.0)

    # 3. Initialize the Building Controller
    print("\n[3] Initializing Building Controller (New Architecture)...")
    controller = BuildingController()

    # 4. Execute the decision
    print("\n[4] Executing Decision (Planner -> Verifier -> ActionMapper -> Service -> Simulation)...")
    metrics = controller.execute_decision(mock_decision, state)

    # 5. Show the final results
    print("\n" + "=" * 60)
    print("  EXECUTION METRICS")
    print("=" * 60)
    print(json.dumps(metrics.to_dict(), indent=2))
    
    # Also log to AuditLogger to verify that module
    print("\n[5] Logging cycle to AuditLogger...")
    logger = DecisionAuditLogger()
    logger.log_cycle(mock_decision, ExecutionPlanner.create_plan(mock_decision), state, metrics)
    print("Cycle logged successfully to CSV and JSON.")
        
if __name__ == "__main__":
    main()

"""Main entrypoint for Eco-Loop Building Agents (Module 4).

Loads current BuildingState, invokes ReasoningEngine, queries Qwen LLM,
validates decision policies, and displays optimization recommendations.
No actions are executed.
"""

from config import AppConfig, load_config
from llm import LLMDecision, ReasoningEngine
from simulator import BuildingState, SimulationOutputParser
from utils.logger import setup_logger


def main() -> None:
    """Initializes and executes Module 4 Qwen AI reasoning workflow."""
    config: AppConfig = load_config()

    logger = setup_logger(
        name="eco_loop",
        level=config.logging.level,
        log_file=config.paths.logs_dir / config.logging.file_name,
        console_output=False,
    )
    logger.info("Initializing %s Module 4 AI Reasoning Engine...", config.project_name)

    print("Loading Building State...")
    parser = SimulationOutputParser(output_dir=config.paths.outputs_dir)
    state: BuildingState = parser.parse()
    print("Building State Loaded.")

    print("Generating Prompt...")
    print("Connecting to Qwen...")
    
    engine = ReasoningEngine()
    decision: LLMDecision = engine.analyze_building_state(state)

    print("Inference Complete.")
    print("Decision Validated.")
    print()

    print("Recommended Actions")
    for action in decision.actions:
        if action.device.upper() in ("AC", "HVAC") and "setpoint" in action.parameter.lower():
            print(f"Increase AC setpoint to {action.value}°C")
        elif action.device.capitalize() == "Lighting":
            print(f"Turn {action.value} Lighting")
        else:
            print(f"Set {action.device} {action.parameter} to {action.value}")

    print("Estimated Energy Saving")
    print(f"{decision.estimated_energy_saving}%")

    print("Comfort Risk")
    print(decision.comfort_risk)

    print("Confidence")
    print(f"{int(decision.confidence * 100)}%")


if __name__ == "__main__":
    main()

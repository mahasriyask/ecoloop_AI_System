"""Scenario Runner for Eco-Loop Building Agents.

Allows safe modification of IDF building parameters by always working from
a copy in building/optimized/. The baseline is never modified.

Usage:
    python run_scenario.py --scenario hot_summer
    python run_scenario.py --scenario cold_winter
    python run_scenario.py --scenario high_occupancy
    python run_scenario.py --scenario custom --epw C:/path/to/custom.epw
"""

import argparse
import shutil
import re
from pathlib import Path

from config import load_config
from llm import LLMDecision, ReasoningEngine
from simulator import BuildingState, SimulationManager, SimulationOutputParser
from utils.logger import setup_logger


# ─── Predefined Scenarios ────────────────────────────────────────────────────

SCENARIOS = {
    "cold_winter": {
        "description": "Cold winter climate (Chicago, IL)",
        "epw": "C:/EnergyPlusV26-1-0/WeatherData/USA_IL_Chicago-OHare.Intl.AP.725300_TMY3.epw",
        "idf_changes": {},
    },
    "hot_summer": {
        "description": "Hot & humid summer climate (Tampa, FL)",
        "epw": "C:/EnergyPlusV26-1-0/WeatherData/USA_FL_Tampa.Intl.AP.722110_TMY3.epw",
        "idf_changes": {},
    },
    "mild_climate": {
        "description": "Mild coastal climate (San Francisco, CA)",
        "epw": "C:/EnergyPlusV26-1-0/WeatherData/USA_CA_San.Francisco.Intl.AP.724940_TMY3.epw",
        "idf_changes": {},
    },
    "high_heat_gain": {
        "description": "High internal equipment heat gain (data center scenario)",
        "epw": None,  # uses default weather
        "idf_changes": {
            # Increase OtherEquipment design level from 352W to 1500W
            "OtherEquipment_gain": 1500,
        },
    },
    "low_heat_gain": {
        "description": "Low internal equipment heat gain (empty office scenario)",
        "epw": None,
        "idf_changes": {
            "OtherEquipment_gain": 100,
        },
    },
}


def copy_baseline_idf(baseline: Path, scenario_name: str, optimized_dir: Path) -> Path:
    """Copies the baseline IDF to the optimized directory for safe modification.

    Args:
        baseline: Path to the baseline IDF file.
        scenario_name: Name of the scenario (used for output filename).
        optimized_dir: Directory to store modified IDFs.

    Returns:
        Path to the copied working IDF file.
    """
    optimized_dir.mkdir(parents=True, exist_ok=True)
    dest = optimized_dir / f"{scenario_name}.idf"
    shutil.copy2(baseline, dest)
    print(f"Copied baseline -> optimized/{dest.name}")
    return dest


def apply_idf_changes(idf_path: Path, changes: dict) -> None:
    """Applies parameter changes to the working IDF copy.

    Args:
        idf_path: Path to the working IDF file.
        changes: Dictionary of changes to apply.
    """
    if not changes:
        return

    with open(idf_path, "r") as f:
        content = f.read()

    original = content

    if "OtherEquipment_gain" in changes:
        new_val = changes["OtherEquipment_gain"]
        # Modify positive OtherEquipment design level (Test 352a)
        content = re.sub(
            r"(OtherEquipment,\s*\n\s*Test 352a,.*?\n(?:.*?\n){3})\s*352,",
            rf"\g<1>    {new_val},",
            content,
            flags=re.DOTALL,
        )
        # Modify negative OtherEquipment design level (Test 352 minus)
        content = re.sub(
            r"(OtherEquipment,\s*\n\s*Test 352 minus,.*?\n(?:.*?\n){3})\s*-352,",
            rf"\g<1>    -{new_val},",
            content,
            flags=re.DOTALL,
        )
        if content != original:
            print(f"Applied IDF change: OtherEquipment heat gain -> {new_val}W")
        else:
            print(f"Warning: Could not find OtherEquipment pattern to modify.")

    with open(idf_path, "w") as f:
        f.write(content)


def run_scenario(scenario_name: str, custom_epw: str = None) -> None:
    """Runs a named scenario: copies baseline, modifies IDF, simulates, and analyses with Qwen.

    Args:
        scenario_name: Name of the scenario to run.
        custom_epw: Optional custom EPW weather file path.
    """
    config = load_config()

    logger = setup_logger(
        name="eco_loop",
        level=config.logging.level,
        log_file=config.paths.logs_dir / config.logging.file_name,
        console_output=False,
    )

    if scenario_name not in SCENARIOS:
        print(f"Unknown scenario '{scenario_name}'. Available:")
        for name, s in SCENARIOS.items():
            print(f"  {name:20s} → {s['description']}")
        return

    scenario = SCENARIOS[scenario_name]
    epw_path = Path(custom_epw) if custom_epw else (
        Path(scenario["epw"]) if scenario["epw"] else config.simulation.default_weather
    )

    print(f"\n{'='*54}")
    print(f"  SCENARIO: {scenario_name.upper()}")
    print(f"  {scenario['description']}")
    print(f"{'='*54}\n")

    # Step 1: Copy baseline IDF safely
    working_idf = copy_baseline_idf(
        baseline=config.simulation.default_idf,
        scenario_name=scenario_name,
        optimized_dir=config.paths.optimized_dir,
    )

    # Step 2: Apply IDF parameter changes to the working copy
    apply_idf_changes(working_idf, scenario.get("idf_changes", {}))

    # Step 3: Run EnergyPlus simulation on the modified copy
    print(f"\nRunning EnergyPlus simulation...")
    print(f"IDF Model File   : {working_idf.name}")
    print(f"EPW Weather File : {epw_path.name}")

    sim_manager = SimulationManager()
    result = sim_manager.run_custom(idf_path=working_idf, weather_path=epw_path)

    if not result.success:
        print("Simulation failed.")
        return

    print("Simulation completed.\n")

    # Step 4: Extract dynamic BuildingState
    parser = SimulationOutputParser(output_dir=config.paths.outputs_dir)
    state: BuildingState = parser.parse()

    # Step 5: Display BEFORE telemetry
    print(f"{'='*54}")
    print(f"  BEFORE: BUILDING TELEMETRY (Scenario: {scenario_name})")
    print(f"{'='*54}")
    print(f"  Scenario              : {scenario['description']}")
    print(f"  IDF Model File        : {working_idf.name}")
    print(f"  EPW Weather File      : {epw_path.name}")
    print(f"  Indoor Temperature    : {state.indoor_temperature:.1f}°C")
    print(f"  Outdoor Temperature   : {state.outdoor_temperature:.1f}°C")
    print(f"  Energy Consumption    : {state.energy_consumption:.2f} kWh")
    print(f"  Occupancy Count       : {int(state.occupancy)} people")
    print(f"  Thermal Comfort PMV   : {state.pmv:.2f}")
    print(f"  Humidity              : {state.humidity:.1f}%")
    print(f"  Simulation Status     : {state.simulation_status}")
    print(f"{'='*54}\n")

    # Step 6: Run Qwen AI Reasoning
    print("Generating Prompt...")
    print("Connecting to Qwen LLM...")
    engine = ReasoningEngine()
    decision: LLMDecision = engine.analyze_building_state(state)
    print("Inference Complete.")
    print("Decision Validated.\n")

    # Step 7: Display AFTER Qwen AI recommendations
    print(f"{'='*54}")
    print(f"  AFTER: QWEN AI OPTIMIZATION RECOMMENDATIONS")
    print(f"{'='*54}")
    print(f"Reasoning Summary:")
    print(f'  "{decision.reasoning}"')
    print()
    print(f"Recommended Control Actions:")
    for action in decision.actions:
        dev = action.device
        param = action.parameter
        val = action.value
        if dev.upper() in ("AC", "HVAC") and "setpoint" in param.lower():
            print(f"  • Device: {dev} | Action: Adjust {param} to {val}°C")
        else:
            print(f"  • Device: {dev} | Action: Set {param} to {val}")
    print()
    print(f"  Estimated Energy Saving : {decision.estimated_energy_saving:.1f}%")
    print(f"  Comfort Impact Level    : {decision.comfort_impact}")
    print(f"  AI Model Confidence     : {int(decision.confidence * 100)}%")
    print(f"{'='*54}\n")


def main() -> None:
    """Parses CLI arguments and runs the requested scenario."""
    parser = argparse.ArgumentParser(
        description="Eco-Loop Building Agents Scenario Runner",
        formatter_class=argparse.RawTextHelpFormatter,
    )
    parser.add_argument(
        "--scenario",
        type=str,
        default="cold_winter",
        help=(
            "Scenario to run. Options:\n"
            + "\n".join(f"  {k:20s} → {v['description']}" for k, v in SCENARIOS.items())
        ),
    )
    parser.add_argument(
        "--epw",
        type=str,
        default=None,
        help="Optional custom EPW weather file path (overrides scenario default).",
    )
    parser.add_argument(
        "--list",
        action="store_true",
        help="List all available scenarios.",
    )

    args = parser.parse_args()

    if args.list:
        print("\nAvailable Scenarios:")
        for name, s in SCENARIOS.items():
            print(f"  {name:20s} → {s['description']}")
        return

    run_scenario(args.scenario, custom_epw=args.epw)


if __name__ == "__main__":
    main()

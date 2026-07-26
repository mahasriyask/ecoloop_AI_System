"""Prompt Builder module for Eco-Loop Building Agents.

Formats system prompts and building state templates into structured prompts for Qwen LLM reasoning.
Follows SOLID principles for prompt construction.
"""

import logging
from pathlib import Path
from typing import Optional

from llm.analysis.engineering_summary import EngineeringSummary
from llm.analysis.trend_analyzer import TrendAnalyzer
from llm.exceptions import PromptGenerationError
from llm.memory.decision_memory import DecisionMemory
from simulator.building_state import BuildingState

logger = logging.getLogger(__name__)


class PromptBuilder:
    """Constructs structured prompts for the Qwen LLM reasoning engine."""

    def __init__(
        self,
        system_prompt_path: Optional[Path] = None,
        template_path: Optional[Path] = None,
        memory: Optional[DecisionMemory] = None,
    ) -> None:
        """Initializes PromptBuilder with prompt file paths and memory.

        Args:
            system_prompt_path: Path to system prompt file.
            template_path: Path to building prompt template file.
            memory: Optional DecisionMemory instance.
        """
        root = Path(__file__).resolve().parent.parent
        self.system_prompt_path = Path(
            system_prompt_path or (root / "prompts" / "system_prompt.txt")
        ).resolve()
        self.template_path = Path(
            template_path or (root / "prompts" / "building_prompt_template.txt")
        ).resolve()
        self.memory = memory or DecisionMemory()

    def get_system_prompt(self) -> str:
        """Loads system prompt text from file."""
        if not self.system_prompt_path.exists():
            logger.error("System prompt file missing: %s", self.system_prompt_path)
            raise PromptGenerationError(
                f"System prompt file not found: '{self.system_prompt_path}'"
            )
        try:
            return self.system_prompt_path.read_text(encoding="utf-8").strip()
        except Exception as err:
            raise PromptGenerationError(
                f"Error reading system prompt from '{self.system_prompt_path}': {err}"
            ) from err

    def build_prompt(self, state: BuildingState) -> str:
        """Formats the building prompt template using a BuildingState instance.

        Args:
            state: BuildingState snapshot instance.

        Returns:
            str: Formatted user prompt string.
        """
        if not isinstance(state, BuildingState):
            raise PromptGenerationError(f"Expected BuildingState instance, got {type(state)}")

        if not self.template_path.exists():
            logger.error("Template file missing: %s", self.template_path)
            raise PromptGenerationError(f"Building prompt template not found: '{self.template_path}'")

        try:
            raw_template = self.template_path.read_text(encoding="utf-8")

            eng_summaries = EngineeringSummary.generate_full_summary(state)
            trends = TrendAnalyzer.analyze_trends(self.memory.get_history())
            
            history_list = self.memory.get_history()
            hist_str = ""
            if not history_list:
                hist_str = "No previous cycles available."
            else:
                for i, (h_state, h_dec) in enumerate(history_list[-3:]):
                    hist_str += f"\nCycle -{len(history_list[-3:])-i}:\n"
                    hist_str += f"  Temp: {h_state.indoor_temperature}°C, PMV: {h_state.pmv}, Energy: {h_state.energy_consumption} kWh\n"
                    if h_dec:
                        actions = ", ".join([f"{a.device} {a.parameter}={a.value}" for a in h_dec.actions])
                        hist_str += f"  Previous LLM Action: {actions}\n"
                        hist_str += f"  Estimated Savings: {h_dec.estimated_energy_saving}%\n"

            formatted_prompt = raw_template.format(
                indoor_temperature=state.indoor_temperature,
                outdoor_temperature=state.outdoor_temperature,
                humidity=state.humidity,
                occupancy=int(state.occupancy),
                pmv=state.pmv,
                energy_consumption=state.energy_consumption,
                engineering_summaries=eng_summaries,
                trends=trends,
                historical_state=hist_str.strip(),
            )
            logger.info("Prompt creation completed successfully.")
            return formatted_prompt.strip()
        except Exception as err:
            logger.error("Failed to build prompt from template: %s", err)
            raise PromptGenerationError(
                f"Error building prompt from template: {err}"
            ) from err

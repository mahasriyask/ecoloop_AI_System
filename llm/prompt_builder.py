"""Prompt Builder module for Eco-Loop Building Agents.

Formats system prompts and building state templates into structured prompts for Qwen LLM reasoning.
Follows SOLID principles for prompt construction.
"""

import logging
from pathlib import Path
from typing import Optional

from llm.exceptions import PromptGenerationError
from simulator.building_state import BuildingState

logger = logging.getLogger(__name__)


class PromptBuilder:
    """Constructs structured prompts for the Qwen LLM reasoning engine."""

    def __init__(
        self,
        system_prompt_path: Optional[Path] = None,
        template_path: Optional[Path] = None,
    ) -> None:
        """Initializes PromptBuilder with prompt file paths.

        Args:
            system_prompt_path: Path to system prompt file.
            template_path: Path to building prompt template file.
        """
        root = Path(__file__).resolve().parent.parent
        self.system_prompt_path = Path(
            system_prompt_path or (root / "prompts" / "system_prompt.txt")
        ).resolve()
        self.template_path = Path(
            template_path or (root / "prompts" / "building_prompt_template.txt")
        ).resolve()

    def get_system_prompt(self) -> str:
        """Loads system prompt text from file.

        Returns:
            str: System prompt text.

        Raises:
            PromptGenerationError: If system prompt file cannot be read.
        """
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

        Raises:
            PromptGenerationError: If template missing or formatting fails.
        """
        if not isinstance(state, BuildingState):
            raise PromptGenerationError(
                f"Expected BuildingState instance, got {type(state)}"
            )

        if not self.template_path.exists():
            logger.error("Template file missing: %s", self.template_path)
            raise PromptGenerationError(
                f"Building prompt template not found: '{self.template_path}'"
            )

        try:
            raw_template = self.template_path.read_text(encoding="utf-8")
            formatted_prompt = raw_template.format(
                timestamp=state.timestamp,
                indoor_temperature=state.indoor_temperature,
                outdoor_temperature=state.outdoor_temperature,
                humidity=state.humidity,
                occupancy=int(state.occupancy),
                energy_consumption=state.energy_consumption,
                cooling_energy=state.cooling_energy,
                heating_energy=state.heating_energy,
                lighting_energy=state.lighting_energy,
                hvac_energy=state.hvac_energy,
                pmv=state.pmv,
                air_quality=state.air_quality,
                simulation_status=state.simulation_status,
            )
            logger.info("Prompt creation completed successfully.")
            return formatted_prompt.strip()
        except Exception as err:
            logger.error("Failed to build prompt from template: %s", err)
            raise PromptGenerationError(
                f"Error building prompt from template: {err}"
            ) from err

"""Reasoning Engine facade for Eco-Loop Building Agents.

Orchestrates PromptBuilder, QwenClient, LLMOutputParser, and DecisionPolicies
to convert building states into validated AI optimization decisions.
Follows SOLID principles (Facade pattern & Dependency Injection).
"""

import logging
from typing import Optional

from llm.models import LLMDecision
from llm.output_parser import LLMOutputParser
from llm.policies import DecisionPolicies
from llm.prompt_builder import PromptBuilder
from llm.qwen_client import QwenClient
from simulator.building_state import BuildingState

logger = logging.getLogger(__name__)


class ReasoningEngine:
    """High-level AI reasoning engine for building energy optimization."""

    def __init__(
        self,
        prompt_builder: Optional[PromptBuilder] = None,
        qwen_client: Optional[QwenClient] = None,
        output_parser: Optional[LLMOutputParser] = None,
        policies: type[DecisionPolicies] = DecisionPolicies,
    ) -> None:
        """Initializes ReasoningEngine with sub-components.

        Args:
            prompt_builder: PromptBuilder instance.
            qwen_client: QwenClient instance.
            output_parser: LLMOutputParser instance.
            policies: DecisionPolicies class reference.
        """
        self.prompt_builder = prompt_builder or PromptBuilder()
        self.qwen_client = qwen_client or QwenClient()
        self.output_parser = output_parser or LLMOutputParser()
        self.policies = policies

    def analyze_building_state(self, state: BuildingState) -> LLMDecision:
        """Processes building state snapshot and produces validated LLMDecision.

        Args:
            state: BuildingState snapshot instance.

        Returns:
            LLMDecision: Validated AI reasoning decision.
        """
        logger.info("Generating Prompt...")
        user_prompt = self.prompt_builder.build_prompt(state)
        system_prompt = self.prompt_builder.get_system_prompt()

        logger.info("Connecting to Qwen...")
        raw_response = self.qwen_client.generate(
            prompt=user_prompt, system_prompt=system_prompt
        )

        logger.info("Inference Complete.")
        decision = self.output_parser.parse(raw_response)

        logger.info("Validating Decision against safety policies...")
        self.policies.validate_decision(decision, state)

        logger.info("Decision Validated.")
        return decision

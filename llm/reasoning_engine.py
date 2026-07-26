"""Reasoning Engine facade for Eco-Loop Building Agents.

Orchestrates PromptBuilder, SelfHostedLLMClient, LLMOutputParser, and DecisionPolicies
to convert building states into validated AI optimization decisions.
Follows SOLID principles (Facade pattern & Dependency Injection).
"""

import logging
from typing import Optional

from llm.api_client import SelfHostedLLMClient
from llm.exceptions import DecisionValidationError
from llm.models import Action, LLMDecision
from llm.output_parser import LLMOutputParser
from llm.policies import DecisionPolicies
from llm.prompt_builder import PromptBuilder
from llm.reasoning.retry_manager import RetryManager
from simulator.building_state import BuildingState

logger = logging.getLogger(__name__)


class ReasoningEngine:
    """High-level AI reasoning engine for building energy optimization."""

    def __init__(
        self,
        prompt_builder: Optional[PromptBuilder] = None,
        llm_client: Optional[SelfHostedLLMClient] = None,
        output_parser: Optional[LLMOutputParser] = None,
        policies: type[DecisionPolicies] = DecisionPolicies,
        qwen_client: Optional[SelfHostedLLMClient] = None,
    ) -> None:
        """Initializes ReasoningEngine with sub-components via Dependency Injection.

        Args:
            prompt_builder: PromptBuilder instance.
            llm_client: SelfHostedLLMClient instance.
            output_parser: LLMOutputParser instance.
            policies: DecisionPolicies class reference.
            qwen_client: Optional backward-compatibility alias for llm_client.
        """
        self.prompt_builder = prompt_builder or PromptBuilder()
        self.llm_client = llm_client or qwen_client or SelfHostedLLMClient()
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

        # Add state to memory before processing
        self.prompt_builder.memory.add_state(state)

        logger.info("Connecting to Self-Hosted OpenAI-Compatible LLM API with RetryManager...")
        retry_manager = RetryManager()
        
        decision = retry_manager.execute_with_retry(
            base_user_prompt=user_prompt,
            system_prompt=system_prompt,
            state=state,
            llm_client=self.llm_client,
            output_parser=self.output_parser,
            policies=self.policies,
        )

        # Attach successful decision to memory
        self.prompt_builder.memory.attach_decision(decision)

        return decision

    def generate_decision(self, state: BuildingState) -> LLMDecision:
        """Generates validated LLM decision from building state. Alias for analyze_building_state."""
        return self.analyze_building_state(state)

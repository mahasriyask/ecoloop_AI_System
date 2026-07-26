"""Retry Manager module for Eco-Loop Building Agents.

Provides autonomous retry loops for LLM decisions, catching validation policies
and low confidence scores, and re-prompting the LLM with explicit feedback.
"""

import logging
from typing import Callable, Optional

from llm.api_client import SelfHostedLLMClient
from llm.exceptions import DecisionValidationError, InvalidLLMResponseError
from llm.models import LLMDecision
from llm.output_parser import LLMOutputParser
from llm.policies import DecisionPolicies
from simulator.building_state import BuildingState

logger = logging.getLogger(__name__)


class RetryManager:
    """Manages the autonomous retry loop for LLM reasoning."""

    def __init__(self, max_retries: int = 3) -> None:
        """Initializes RetryManager.

        Args:
            max_retries: Maximum number of times to retry a failed LLM inference.
        """
        self.max_retries = max_retries

    def execute_with_retry(
        self,
        base_user_prompt: str,
        system_prompt: str,
        state: BuildingState,
        llm_client: SelfHostedLLMClient,
        output_parser: LLMOutputParser,
        policies: type[DecisionPolicies],
    ) -> LLMDecision:
        """Executes the LLM inference loop, catching validation errors and re-prompting."""
        
        current_prompt = base_user_prompt
        last_error = None
        
        for attempt in range(1, self.max_retries + 1):
            logger.info("Executing LLM Inference (Attempt %s/%s)...", attempt, self.max_retries)
            
            try:
                raw_response = llm_client.generate(prompt=current_prompt, system_prompt=system_prompt)
                decision = output_parser.parse(raw_response)
                
                logger.info("Validating decision against safety policies...")
                policies.validate_decision(decision, state)
                
                # Confidence Handling
                if decision.confidence >= 0.85:
                    logger.info("Decision accepted with high confidence (%.2f).", decision.confidence)
                    return decision
                elif decision.confidence >= 0.60:
                    logger.warning("Decision accepted with marginal confidence (%.2f). Enforced strict checks.", decision.confidence)
                    return decision
                else:
                    raise DecisionValidationError(f"Confidence too low ({decision.confidence}). Please rethink the decision and provide higher confidence.")

            except (DecisionValidationError, InvalidLLMResponseError) as err:
                logger.warning("Attempt %s failed: %s", attempt, err)
                last_error = err
                
                if attempt < self.max_retries:
                    logger.info("Regenerating prompt with error feedback...")
                    current_prompt = (
                        f"{base_user_prompt}\n\n"
                        f"====================================================\n"
                        f"PREVIOUS ATTEMPT FAILED VALIDATION\n"
                        f"====================================================\n"
                        f"Your previous decision violated the following rule:\n"
                        f"{err}\n"
                        f"Please analyze the situation again and generate a corrected JSON decision.\n"
                    )
                else:
                    logger.error("Max retries reached. Failing over to safe baseline.")
                    raise err
                    
        raise last_error # Should never reach here due to raise in loop

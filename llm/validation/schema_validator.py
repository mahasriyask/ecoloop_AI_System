"""Schema Validator for Eco-Loop Building Agents.

Validates the structure and basic data types of LLM actions and decisions.
"""

import logging
from typing import Any, Dict, List

from llm.exceptions import DecisionValidationError
from llm.models import Action

logger = logging.getLogger(__name__)


class SchemaValidator:
    """Validates basic syntax, structure, and types of LLM outputs."""

    @classmethod
    def validate_confidence(cls, confidence: float) -> float:
        if not (0.0 <= confidence <= 1.0):
            logger.error("Schema violation: Invalid confidence score: %s", confidence)
            raise DecisionValidationError(f"Confidence must be between 0.0 and 1.0, got {confidence}")
        return confidence

    @classmethod
    def validate_priority(cls, priority: str) -> str:
        valid_priorities = {"low", "medium", "high"}
        p_lower = str(priority).strip().lower()
        if p_lower not in valid_priorities:
            logger.error("Schema violation: Invalid priority level: %s", priority)
            raise DecisionValidationError(f"Priority must be one of {valid_priorities}, got '{priority}'")
        return p_lower

    @classmethod
    def validate_comfort_impact(cls, impact: str) -> str:
        valid_impacts = {"low", "medium", "high"}
        i_lower = str(impact).strip().lower()
        if i_lower not in valid_impacts:
            logger.error("Schema violation: Invalid comfort impact level: %s", impact)
            raise DecisionValidationError(f"Comfort impact must be one of {valid_impacts}, got '{impact}'")
        return i_lower.capitalize()

    @classmethod
    def validate_actions(cls, actions: List[Action]) -> List[Action]:
        if not actions or not isinstance(actions, list):
            logger.error("Schema violation: Empty or invalid action list: %s", actions)
            raise DecisionValidationError("LLM decision must contain at least one valid control action.")
        return actions

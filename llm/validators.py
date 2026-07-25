"""Validator module for LLM response fields and decision schema bounds.

Validates confidence bounds, priority levels, comfort risk levels, and action list structure.
Follows SOLID principles for single-responsibility input validation.
"""

import logging
from typing import Any, Dict, List

from llm.exceptions import DecisionValidationError
from llm.models import Action

logger = logging.getLogger(__name__)


class DecisionValidator:
    """Validates structural and numeric integrity of LLM outputs."""

    VALID_PRIORITIES = {"low", "medium", "high"}
    VALID_COMFORT_RISKS = {"low", "medium", "high"}

    @classmethod
    def validate_confidence(cls, confidence: float) -> float:
        """Validates confidence is between 0.0 and 1.0.

        Args:
            confidence: Confidence score float.

        Returns:
            float: Validated confidence score.

        Raises:
            DecisionValidationError: If out of bounds.
        """
        if not (0.0 <= confidence <= 1.0):
            logger.error("Invalid confidence score: %s", confidence)
            raise DecisionValidationError(
                f"Confidence must be between 0.0 and 1.0, got {confidence}"
            )
        return confidence

    @classmethod
    def validate_priority(cls, priority: str) -> str:
        """Validates priority is low, medium, or high.

        Args:
            priority: Priority string.

        Returns:
            str: Validated priority string in lowercase.

        Raises:
            DecisionValidationError: If invalid priority string.
        """
        p_lower = str(priority).strip().lower()
        if p_lower not in cls.VALID_PRIORITIES:
            logger.error("Invalid priority level: %s", priority)
            raise DecisionValidationError(
                f"Priority must be one of {cls.VALID_PRIORITIES}, got '{priority}'"
            )
        return p_lower

    @classmethod
    def validate_comfort_risk(cls, comfort_risk: str) -> str:
        """Validates comfort_risk is Low, Medium, or High.

        Args:
            comfort_risk: Comfort risk string.

        Returns:
            str: Validated comfort risk title-cased.

        Raises:
            DecisionValidationError: If invalid comfort risk string.
        """
        risk_lower = str(comfort_risk).strip().lower()
        if risk_lower not in cls.VALID_COMFORT_RISKS:
            logger.error("Invalid comfort risk level: %s", comfort_risk)
            raise DecisionValidationError(
                f"Comfort risk must be 'Low', 'Medium', or 'High', got '{comfort_risk}'"
            )
        return risk_lower.capitalize()

    @classmethod
    def validate_actions(cls, actions: List[Action]) -> List[Action]:
        """Validates actions list is non-empty and items are Action dataclasses.

        Args:
            actions: List of Action objects.

        Returns:
            List[Action]: Validated actions list.

        Raises:
            DecisionValidationError: If list is empty or invalid.
        """
        if not actions or len(actions) == 0:
            logger.error("Empty action list in LLM decision.")
            raise DecisionValidationError("Actions list must not be empty.")

        for act in actions:
            if not isinstance(act, Action):
                raise DecisionValidationError(f"Invalid Action instance: {act}")
            if not act.device or not act.parameter:
                raise DecisionValidationError(f"Action missing device or parameter: {act}")

        return actions

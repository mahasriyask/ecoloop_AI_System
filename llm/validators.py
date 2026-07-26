"""Validator module for LLM response fields and decision schema bounds.

Validates confidence bounds, priority levels, comfort risk levels, and action list structure.
Follows SOLID principles for single-responsibility input validation.
"""

import logging
from typing import Any, Dict, List

from llm.exceptions import DecisionValidationError
from llm.models import Action
from llm.validation.schema_validator import SchemaValidator
from llm.validation.safety_validator import SafetyValidator

logger = logging.getLogger(__name__)


class DecisionValidator:
    """Coordinator for multi-stage validation: Syntax -> Schema -> Safety."""

    @classmethod
    def validate_confidence(cls, confidence: float) -> float:
        return SchemaValidator.validate_confidence(confidence)

    @classmethod
    def validate_priority(cls, priority: str) -> str:
        return SchemaValidator.validate_priority(priority)

    @classmethod
    def validate_comfort_impact(cls, impact: str) -> str:
        return SchemaValidator.validate_comfort_impact(impact)

    @classmethod
    def validate_actions(cls, actions: List[Action]) -> List[Action]:
        SchemaValidator.validate_actions(actions)
        SafetyValidator.validate_actions(actions)
        return actions

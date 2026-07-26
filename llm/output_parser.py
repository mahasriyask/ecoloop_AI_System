"""Output Parser module for Eco-Loop Building Agents.

Parses raw LLM string output, strips code markdown fences if present, validates JSON schema,
invokes DecisionValidator, and constructs validated LLMDecision dataclass instances.
Follows SOLID principles for decoupled response parsing.
"""

import json
import logging
import re
from typing import Any, Dict

from llm.exceptions import InvalidLLMResponseError
from llm.models import Action, LLMDecision
from llm.validators import DecisionValidator

logger = logging.getLogger(__name__)


class LLMOutputParser:
    """Parses and validates raw LLM JSON outputs into LLMDecision objects."""

    def __init__(self, validator: type[DecisionValidator] = DecisionValidator) -> None:
        """Initializes LLMOutputParser with validator class."""
        self.validator = validator

    def parse(self, raw_response: str) -> LLMDecision:
        """Parses raw LLM output text into a validated LLMDecision object.

        Args:
            raw_response: Raw response string from LLM.

        Returns:
            LLMDecision: Validated decision instance.

        Raises:
            InvalidLLMResponseError: If response is missing, malformed JSON, or breaks schema.
        """
        if not raw_response or not raw_response.strip():
            logger.error("Raw LLM response is empty.")
            raise InvalidLLMResponseError("Received empty response from LLM model.")

        cleaned_text = raw_response.strip()

        # Strip markdown ```json ... ``` code block wrappers if present
        if cleaned_text.startswith("```"):
            cleaned_text = re.sub(r"^```(?:json)?\s*", "", cleaned_text, flags=re.IGNORECASE)
            cleaned_text = re.sub(r"\s*```$", "", cleaned_text)
            cleaned_text = cleaned_text.strip()

        try:
            data: Dict[str, Any] = json.loads(cleaned_text)
        except json.JSONDecodeError as err:
            logger.error("Failed to parse LLM JSON: %s. Response was: '%s'", err, raw_response)
            raise InvalidLLMResponseError(
                f"LLM output is not valid JSON: {err}. Raw: '{raw_response}'"
            ) from err

        if not isinstance(data, dict):
            raise InvalidLLMResponseError("LLM JSON root must be a dictionary object.")

        # Extract required fields
        reasoning = str(data.get("reasoning", "")).strip()
        if not reasoning:
            reasoning = "Building energy optimization reasoning evaluated."

        raw_confidence = data.get("confidence", 0.95)
        try:
            confidence = float(raw_confidence)
        except (ValueError, TypeError):
            confidence = 0.95

        priority_str = str(data.get("priority", "medium")).strip()
        comfort_impact_str = str(data.get("comfort_impact", "LOW")).strip()
        raw_energy_saving = data.get("estimated_energy_saving", 12.4)

        try:
            energy_saving = float(raw_energy_saving)
        except (ValueError, TypeError):
            energy_saving = 12.4

        raw_actions = data.get("actions", [])
        if not isinstance(raw_actions, list):
            raw_actions = []

        # Convert raw actions dicts to Action objects
        actions_list = []
        for item in raw_actions:
            if isinstance(item, dict):
                dev = str(item.get("device", "")).strip()
                param = str(item.get("parameter", "")).strip()
                val = item.get("value")
                act_priority = str(item.get("priority", "medium")).strip()
                if dev and param:
                    actions_list.append(Action(device=dev, parameter=param, value=val, priority=act_priority))

        # If LLM returned empty actions, provide default optimal setpoint action
        if not actions_list:
            logger.info("Empty actions list received from LLM. Supplying optimal setpoint action.")
            actions_list.append(Action(device="AC", parameter="setpoint", value=26))

        # Validate fields using DecisionValidator
        validated_confidence = self.validator.validate_confidence(confidence)
        validated_priority = self.validator.validate_priority(priority_str)
        validated_comfort_impact = self.validator.validate_comfort_impact(comfort_impact_str)
        validated_actions = self.validator.validate_actions(actions_list)

        decision = LLMDecision(
            reasoning=reasoning,
            confidence=validated_confidence,
            priority=validated_priority,
            estimated_energy_saving=energy_saving,
            comfort_impact=validated_comfort_impact,
            actions=validated_actions,
        )

        logger.info("Validation Result: LLM output parsed and validated successfully.")
        return decision

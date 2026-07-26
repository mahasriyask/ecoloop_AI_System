"""Module 4 unit tests for Eco-Loop Building Agents.

Verifies prompt generation, invalid JSON parsing, malformed response handling,
policy validation, confidence bounds validation, action validation, and dataclass creation.
"""

from pathlib import Path
import pytest

from llm import (
    Action,
    DecisionPolicies,
    DecisionValidationError,
    DecisionValidator,
    InvalidLLMResponseError,
    LLMDecision,
    LLMOutputParser,
    PromptBuilder,
    QwenClient,
    ReasoningEngine,
)
from simulator import BuildingState


def test_action_and_decision_dataclasses() -> None:
    """Test Action and LLMDecision dataclasses creation and dictionary conversion."""
    act1 = Action(device="AC", parameter="setpoint", value=26)
    act2 = Action(device="Lighting", parameter="state", value="OFF")

    decision = LLMDecision(
        reasoning="Room is unoccupied",
        confidence=0.95,
        priority="medium",
        estimated_energy_saving=12.4,
        comfort_impact="Low",
        actions=[act1, act2],
    )

    assert decision.confidence == 0.95
    assert decision.priority == "medium"
    assert decision.comfort_impact == "Low"
    assert len(decision.actions) == 2

    d_dict = decision.to_dict()
    assert d_dict["confidence"] == 0.95
    assert len(d_dict["actions"]) == 2


def test_prompt_generation() -> None:
    """Test PromptBuilder prompt creation from BuildingState."""
    pb = PromptBuilder()
    sys_prompt = pb.get_system_prompt()
    assert "EcoLoop AI" in sys_prompt

    state = BuildingState(
        indoor_temperature=24.5,
        outdoor_temperature=35.2,
        occupancy=8.0,
    )
    user_prompt = pb.build_prompt(state)
    assert "24.5" in user_prompt
    assert "35.2" in user_prompt
    assert "8" in user_prompt


def test_decision_validator() -> None:
    """Test DecisionValidator field boundary checks."""
    assert DecisionValidator.validate_confidence(0.95) == 0.95
    with pytest.raises(DecisionValidationError):
        DecisionValidator.validate_confidence(1.5)

    assert DecisionValidator.validate_priority("MEDIUM") == "medium"
    with pytest.raises(DecisionValidationError):
        DecisionValidator.validate_priority("URGENT")

    assert DecisionValidator.validate_comfort_impact("low") == "Low"
    with pytest.raises(DecisionValidationError):
        DecisionValidator.validate_comfort_impact("Extreme")

    act = Action(device="AC", parameter="setpoint", value=26)
    assert len(DecisionValidator.validate_actions([act])) == 1
    with pytest.raises(DecisionValidationError):
        DecisionValidator.validate_actions([])


def test_output_parser_valid_and_invalid() -> None:
    """Test LLMOutputParser on valid, malformed, and code-fence wrapped responses."""
    parser = LLMOutputParser()

    valid_json = """```json
    {
      "reasoning": "Unoccupied zone",
      "confidence": 0.9,
      "priority": "low",
      "estimated_energy_saving": 10.0,
      "comfort_impact": "Low",
      "actions": [{"device": "AC", "parameter": "setpoint", "value": 26}]
    }
    ```"""

    decision = parser.parse(valid_json)
    assert decision.confidence == 0.9
    assert decision.actions[0].value == 26

    # Test empty / invalid JSON
    with pytest.raises(InvalidLLMResponseError):
        parser.parse("")

    with pytest.raises(InvalidLLMResponseError):
        parser.parse("Not JSON text")


def test_policy_validation() -> None:
    """Test DecisionPolicies safety boundary checks."""
    state = BuildingState(occupancy=5.0, pmv=0.1)
    
    # Valid setpoint 26
    valid_dec = LLMDecision(
        reasoning="Optimize AC",
        confidence=0.9,
        priority="low",
        estimated_energy_saving=5.0,
        comfort_impact="Low",
        actions=[Action(device="AC", parameter="setpoint", value=26)],
    )
    assert DecisionPolicies.validate_decision(valid_dec, state) is True

    # Invalid setpoint 18°C (< 22°C limit)
    invalid_ac = LLMDecision(
        reasoning="Cool aggressively",
        confidence=0.9,
        priority="high",
        estimated_energy_saving=0.0,
        comfort_impact="High",
        actions=[Action(device="AC", parameter="setpoint", value=18)],
    )
    with pytest.raises(DecisionValidationError):
        DecisionPolicies.validate_decision(invalid_ac, state)

    # Invalid light OFF when occupancy = 5 (> 0 limit)
    invalid_light = LLMDecision(
        reasoning="Turn off light",
        confidence=0.9,
        priority="high",
        estimated_energy_saving=2.0,
        comfort_impact="Medium",
        actions=[Action(device="Lighting", parameter="state", value="OFF")],
    )
    with pytest.raises(DecisionValidationError):
        DecisionPolicies.validate_decision(invalid_light, state)


def test_reasoning_engine() -> None:
    """Test end-to-end ReasoningEngine execution."""
    engine = ReasoningEngine()
    state = BuildingState(occupancy=0.0)
    decision = engine.analyze_building_state(state)

    assert isinstance(decision, LLMDecision)
    assert decision.confidence > 0.0
    assert len(decision.actions) > 0

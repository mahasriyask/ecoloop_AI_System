"""Unit tests for ActionMapper, IDFEditor, and BuildingController."""

import shutil
from pathlib import Path
import pytest

from controller.action_mapper import ActionMapper
from controller.building_controller import BuildingController
from controller.idf_editor import IDFEditor
from llm.models import Action, LLMDecision


def test_action_mapper():
    decision = LLMDecision(
        reasoning="Test reasoning",
        confidence=0.9,
        priority="HIGH",
        estimated_energy_saving=10.0,
        comfort_impact="LOW",
        actions=[
            Action(device="AC", parameter="setpoint", value=25.0, priority="HIGH"),
            Action(device="Lighting", parameter="state", value="OFF", priority="MEDIUM"),
        ],
    )

    requests = ActionMapper.map_decision(decision)
    assert len(requests) == 2
    assert requests[0].tool_name == "set_ac_setpoint"
    assert requests[0].arguments == {"value": 25.0}
    assert requests[1].tool_name == "set_lighting"
    assert requests[1].arguments == {"state": "OFF"}


def test_idf_editor_load_modify_save(tmp_path):
    # Copy baseline idf to temp path
    base_idf = Path(__file__).resolve().parent.parent / "building" / "baseline" / "building.idf"
    test_idf = tmp_path / "test_building.idf"
    shutil.copy2(base_idf, test_idf)

    editor = IDFEditor(idf_path=test_idf)
    editor.set_ac_setpoint(26.0)
    editor.set_heating_setpoint(21.0)
    editor.set_fan_speed("HIGH")
    editor.save(test_idf)

    content = test_idf.read_text(encoding="utf-8")
    assert "Cooling_Setpoint_Sch" in content
    assert "26.0" in content
    assert "Heating_Setpoint_Sch" in content
    assert "21.0" in content


def test_idf_editor_reset(tmp_path):
    base_idf = Path(__file__).resolve().parent.parent / "building" / "baseline" / "building.idf"
    test_idf = tmp_path / "test_building.idf"
    shutil.copy2(base_idf, test_idf)

    editor = IDFEditor(idf_path=test_idf)
    editor.set_ac_setpoint(26.0)
    editor.save(test_idf)

    # Perform reset
    editor.reset()
    content = test_idf.read_text(encoding="utf-8")
    assert "26.0" not in content

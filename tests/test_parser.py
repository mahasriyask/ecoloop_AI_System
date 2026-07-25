"""Module 3 unit tests for Eco-Loop Building Agents.

Verifies CSV parsing, missing column handling, invalid file validation,
HistoryManager persistence, BuildingState creation, and MetricsExtractor output.
"""

from pathlib import Path
import pytest

from simulator import (
    BuildingState,
    ComfortMetrics,
    CorruptFileError,
    EnergyMetrics,
    HistoryManager,
    InvalidOutputError,
    MetricsExtractor,
    MissingColumnError,
    OccupancyMetrics,
    OutputValidator,
    SimulationOutputParser,
)


def test_building_state_creation() -> None:
    """Test BuildingState instantiation and serialization to dict."""
    state = BuildingState(
        indoor_temperature=24.5,
        outdoor_temperature=35.2,
        humidity=55.0,
        occupancy=8.0,
        energy_consumption=810.4,
        cooling_energy=230.0,
        heating_energy=0.0,
        lighting_energy=45.0,
        hvac_energy=280.0,
        pmv=0.18,
        air_quality="Good",
        simulation_status="Success",
    )

    assert state.indoor_temperature == 24.5
    assert state.outdoor_temperature == 35.2
    assert state.energy_consumption == 810.4
    assert state.occupancy == 8.0
    assert state.pmv == 0.18
    assert state.simulation_status == "Success"

    state_dict = state.to_dict()
    assert state_dict["indoor_temperature"] == 24.5
    assert state_dict["simulation_status"] == "Success"


def test_metrics_extractor() -> None:
    """Test MetricsExtractor extraction methods."""
    extractor = MetricsExtractor()
    sample_data = {
        "indoor_temperature": "24.5",
        "outdoor_temperature": "35.2",
        "energy_consumption": "810.4",
        "cooling_energy": "230",
        "heating_energy": "0",
        "lighting_energy": "45",
        "hvac_energy": "280",
        "pmv": "0.18",
        "occupancy": "8",
        "air_quality": "Good",
    }

    energy: EnergyMetrics = extractor.extract_energy(sample_data)
    assert energy.total_energy_kwh == 810.4
    assert energy.cooling_energy_kwh == 230.0

    temps = extractor.extract_temperature(sample_data)
    assert temps["indoor_temperature"] == 24.5
    assert temps["outdoor_temperature"] == 35.2

    comfort: ComfortMetrics = extractor.extract_comfort(sample_data)
    assert comfort.pmv == 0.18
    assert comfort.air_quality == "Good"

    occ: OccupancyMetrics = extractor.extract_occupancy(sample_data)
    assert occ.occupancy_count == 8.0


def test_output_validator(tmp_path: Path) -> None:
    """Test OutputValidator file validation and column checks."""
    validator = OutputValidator()

    non_existent = tmp_path / "missing.csv"
    with pytest.raises(InvalidOutputError):
        validator.validate_csv_file(non_existent)

    empty_file = tmp_path / "empty.csv"
    empty_file.write_text("")
    with pytest.raises(CorruptFileError):
        validator.validate_csv_file(empty_file)

    headers = ["Date/Time", "Temperature", "Energy"]
    assert validator.validate_columns(headers, ["Temperature"]) is True

    with pytest.raises(MissingColumnError):
        validator.validate_columns(headers, ["Pressure"])


def test_csv_parser(tmp_path: Path) -> None:
    """Test SimulationOutputParser loading CSV and parsing to BuildingState."""
    csv_file = tmp_path / "sample_out.csv"
    csv_file.write_text(
        "Date/Time,indoor_temperature,outdoor_temperature,energy_consumption,occupancy,pmv\n"
        "01/01 01:00,22.0,30.0,750.0,5,0.10\n"
        "01/01 02:00,24.5,35.2,810.4,8,0.18\n",
        encoding="utf-8",
    )

    parser = SimulationOutputParser(output_dir=tmp_path)
    records = parser.load_csv(csv_file)
    assert len(records) == 2
    assert records[-1]["indoor_temperature"] == "24.5"

    state = parser.parse(csv_file)
    assert state.indoor_temperature == 24.5
    assert state.outdoor_temperature == 35.2
    assert state.energy_consumption == 810.4
    assert state.occupancy == 8.0
    assert state.pmv == 0.18


def test_history_manager() -> None:
    """Test HistoryManager saving, retrieving latest, previous, and trends."""
    hm = HistoryManager(max_history_size=5)
    assert hm.get_latest() is None
    assert hm.get_previous() is None

    s1 = BuildingState(indoor_temperature=22.0, energy_consumption=700.0)
    s2 = BuildingState(indoor_temperature=24.5, energy_consumption=810.4)

    hm.save_state(s1)
    assert hm.get_latest() == s1
    assert hm.get_previous() is None

    hm.save_state(s2)
    assert hm.get_latest() == s2
    assert hm.get_previous() == s1

    last_2 = hm.get_last_n(2)
    assert len(last_2) == 2

    trend = hm.get_trend("indoor_temperature")
    assert trend["count"] == 2
    assert trend["latest"] == 24.5
    assert trend["direction"] == "Increasing"

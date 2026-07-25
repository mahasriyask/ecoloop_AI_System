"""Module 2 tests for Eco-Loop Building Agents.

Verifies EnergyPlus detection, IDF model validation, EPW weather file validation,
simulation manager execution, and output file generation.
"""

from pathlib import Path
from config import AppConfig, load_config
from simulator import (
    EnergyPlusRunner,
    IDFManager,
    PathManager,
    SimulationManager,
    WeatherManager,
)


def test_energyplus_executable_exists() -> None:
    """Verify EnergyPlus binary exists and can be validated."""
    pm = PathManager.create()
    assert pm.energyplus_executable.exists()

    runner = EnergyPlusRunner(pm.energyplus_executable)
    assert runner.validate_installation() is True


def test_weather_file_exists() -> None:
    """Verify baseline EPW weather file exists and validates."""
    config: AppConfig = load_config()
    wm = WeatherManager(config.simulation.default_weather)
    assert wm.validate() is True

    info = wm.get_weather_info()
    assert "city" in info
    assert info["city"] != ""


def test_idf_file_exists() -> None:
    """Verify baseline IDF file exists and can be loaded."""
    config: AppConfig = load_config()
    im = IDFManager(
        baseline_idf=config.simulation.default_idf,
        optimized_dir=config.paths.optimized_dir,
    )
    loaded_idf = im.load()
    assert loaded_idf.exists()
    assert loaded_idf.suffix.lower() == ".idf"


def test_idf_duplicate_and_reset(tmp_path: Path) -> None:
    """Verify IDFManager duplicate to working and reset methods."""
    config: AppConfig = load_config()
    opt_dir = tmp_path / "optimized"
    im = IDFManager(
        baseline_idf=config.simulation.default_idf,
        optimized_dir=opt_dir,
    )
    working_idf = im.copy_to_working()
    assert working_idf.exists()
    assert working_idf.stat().st_size > 0

    reset_idf = im.reset()
    assert reset_idf.exists()


def test_simulation_runs_successfully(tmp_path: Path) -> None:
    """Verify baseline EnergyPlus simulation runs successfully and creates outputs."""
    config: AppConfig = load_config()
    out_dir = tmp_path / "outputs"

    runner = EnergyPlusRunner(config.simulation.energyplus_path)
    idf_manager = IDFManager(
        baseline_idf=config.simulation.default_idf,
        optimized_dir=config.paths.optimized_dir,
    )
    weather_manager = WeatherManager(
        default_weather=config.simulation.default_weather
    )

    sim_manager = SimulationManager(
        runner=runner,
        idf_manager=idf_manager,
        weather_manager=weather_manager,
    )

    result = sim_manager.run_baseline(output_dir=out_dir)

    assert result.success is True
    assert result.return_code == 0
    assert result.output_dir.exists()
    assert len(result.output_files) > 0

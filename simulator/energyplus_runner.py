"""EnergyPlus runner module for Eco-Loop Building Agents.

Encapsulates subprocess execution of the EnergyPlus binary, installation validation,
PostProcess ReadVarsESO execution, path validation, output checking, and structured result extraction.
Follows SOLID principles for single-responsibility subprocess execution.
"""

import logging
import shutil
import subprocess
import tempfile
import time
from dataclasses import dataclass
from pathlib import Path
from typing import List

from simulator.exceptions import (
    EnergyPlusNotFoundError,
    InvalidIDFError,
    InvalidWeatherFileError,
    SimulationFailedError,
)

logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class SimulationResult:
    """Encapsulates the execution result and metadata of an EnergyPlus run."""

    success: bool
    return_code: int
    stdout: str
    stderr: str
    execution_time_seconds: float
    output_dir: Path
    output_files: List[Path]


class EnergyPlusRunner:
    """Executes EnergyPlus binary simulations via subprocess."""

    def __init__(self, energyplus_executable: Path) -> None:
        """Initializes runner with EnergyPlus binary path.

        Args:
            energyplus_executable: Path to energyplus executable.
        """
        self.energyplus_executable = Path(energyplus_executable).resolve()

    def validate_installation(self) -> bool:
        """Validates that the EnergyPlus executable exists and runs properly.

        Returns:
            bool: True if valid installation.

        Raises:
            EnergyPlusNotFoundError: If executable is missing or fails verification.
        """
        if not self.energyplus_executable.exists():
            raise EnergyPlusNotFoundError(
                f"EnergyPlus executable not found at '{self.energyplus_executable}'."
            )

        try:
            res = subprocess.run(
                [str(self.energyplus_executable), "--version"],
                capture_output=True,
                text=True,
                check=False,
                timeout=10,
            )
            if res.returncode == 0:
                logger.info(
                    "EnergyPlus detected: %s",
                    res.stdout.strip().splitlines()[0] if res.stdout else "Verified",
                )
                return True
            raise EnergyPlusNotFoundError(
                f"EnergyPlus --version check failed with code {res.returncode}: {res.stderr}"
            )
        except Exception as err:
            if isinstance(err, EnergyPlusNotFoundError):
                raise
            raise EnergyPlusNotFoundError(
                f"Failed to execute EnergyPlus at '{self.energyplus_executable}': {err}"
            ) from err

    def run(
        self,
        idf_path: Path,
        weather_path: Path,
        output_dir: Path,
    ) -> SimulationResult:
        """Executes EnergyPlus simulation run and invokes ReadVarsESO post-processor.

        Args:
            idf_path: Path to building IDF model.
            weather_path: Path to EPW weather file.
            output_dir: Output directory for simulation artifacts.

        Returns:
            SimulationResult: Result dataclass with stdout/stderr and output files.

        Raises:
            InvalidIDFError: If IDF path is invalid.
            InvalidWeatherFileError: If EPW path is invalid.
            SimulationFailedError: If simulation execution fails.
        """
        self.validate_installation()

        idf = Path(idf_path).resolve()
        weather = Path(weather_path).resolve()
        final_out_dir = Path(output_dir).resolve()

        if not idf.exists() or idf.suffix.lower() != ".idf":
            raise InvalidIDFError(f"IDF file missing or invalid extension: '{idf}'")

        if not weather.exists() or weather.suffix.lower() != ".epw":
            raise InvalidWeatherFileError(
                f"Weather file missing or invalid extension: '{weather}'"
            )

        final_out_dir.mkdir(parents=True, exist_ok=True)

        # Run EnergyPlus in a system temp directory that is guaranteed to be free of
        # OneDrive/Defender file locks which prevent ReadVarsESO from writing eplusout.csv.
        with tempfile.TemporaryDirectory(prefix="ecoloop_sim_") as tmp_str:
            tmp_dir = Path(tmp_str)

            cmd = [
                str(self.energyplus_executable),
                "-w",
                str(weather),
                "-d",
                str(tmp_dir),
                "-x",
                str(idf),
            ]

            logger.info("Simulation Started (temp dir: %s)", tmp_dir)
            logger.info("IDF Path: %s", idf)
            logger.info("Weather Path: %s", weather)

            start_time = time.time()
            try:
                proc = subprocess.run(
                    cmd,
                    capture_output=True,
                    text=True,
                    check=False,
                )
                elapsed_time = round(time.time() - start_time, 2)
            except Exception as err:
                elapsed_time = round(time.time() - start_time, 2)
                logger.error("Simulation Failed after %s seconds: %s", elapsed_time, err)
                raise SimulationFailedError(
                    f"EnergyPlus process failed to run: {err}"
                ) from err

            success = proc.returncode == 0 and self.check_output(tmp_dir)

            if not success:
                logger.error(
                    "Simulation Failed after %s seconds (returncode: %s)",
                    elapsed_time,
                    proc.returncode,
                )
                logger.error("EnergyPlus stderr: %s", proc.stderr)
                raise SimulationFailedError(
                    f"EnergyPlus simulation failed with code {proc.returncode}. Stderr: {proc.stderr}"
                )

            # Run ReadVarsESO in the temp directory — no file locks here
            readvars_exec = self.energyplus_executable.parent / "PostProcess" / "ReadVarsESO.exe"
            if not readvars_exec.exists():
                readvars_exec = self.energyplus_executable.parent / "ReadVarsESO.exe"

            if readvars_exec.exists():
                try:
                    rv_result = subprocess.run(
                        [str(readvars_exec)],
                        cwd=str(tmp_dir),
                        capture_output=True,
                        check=False,
                        timeout=30,
                    )
                    if rv_result.returncode == 0:
                        logger.info("ReadVarsESO generated fresh eplusout.csv in temp dir.")
                    else:
                        logger.warning(
                            "ReadVarsESO returned code %d: %s",
                            rv_result.returncode,
                            rv_result.stderr[:200],
                        )
                except Exception as err:
                    logger.warning("ReadVarsESO post-processing warning: %s", err)

            # Copy all output files from temp dir to the final project outputs directory.
            # For eplusout.csv: OneDrive may hold an exclusive read lock on the existing file,
            # so we write the fresh CSV under a new name 'eplusout_fresh.csv' that has no lock.
            for src_file in tmp_dir.iterdir():
                if src_file.name.lower() == "eplusout.csv":
                    # Write to a new filename to bypass OneDrive file lock
                    dest_file = final_out_dir / "eplusout_fresh.csv"
                else:
                    dest_file = final_out_dir / src_file.name
                try:
                    shutil.copy2(src_file, dest_file)
                except Exception as copy_err:
                    logger.warning("Could not copy %s to outputs: %s", src_file.name, copy_err)

            output_files = list(final_out_dir.glob("*"))

        logger.info("Simulation Completed successfully in %.2f seconds", elapsed_time)

        return SimulationResult(
            success=True,
            return_code=proc.returncode,
            stdout=proc.stdout,
            stderr=proc.stderr,
            execution_time_seconds=elapsed_time,
            output_dir=final_out_dir,
            output_files=output_files,
        )

    def check_output(self, output_dir: Path) -> bool:
        """Checks if expected simulation output files were generated.

        Args:
            output_dir: Simulation output directory.

        Returns:
            bool: True if output files exist and do not contain Fatal errors.
        """
        out_dir = Path(output_dir)
        if not out_dir.exists():
            return False

        err_files = list(out_dir.glob("*.err")) + list(out_dir.glob("eplusout.err"))
        if err_files:
            err_content = err_files[0].read_text(errors="ignore")
            if "Fatal" in err_content:
                logger.error(
                    "EnergyPlus err file contains Fatal error: %s", err_files[0]
                )
                return False

        files = list(out_dir.glob("*"))
        return len(files) > 0

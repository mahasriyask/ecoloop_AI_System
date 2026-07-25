"""Logging utility module for Eco-Loop Building Agents.

Provides structured logging configuration supporting console and file logging.
Follows SOLID principles for decoupled diagnostic reporting.
"""

import logging
import sys
from pathlib import Path
from typing import Optional


def setup_logger(
    name: str = "eco_loop",
    level: str = "INFO",
    log_file: Optional[Path] = None,
    console_output: bool = True,
) -> logging.Logger:
    """Configures and returns a structured logger instance.

    Args:
        name: Logger module identifier.
        level: Logging level (e.g. DEBUG, INFO, WARNING, ERROR).
        log_file: Optional Path to write log output file.
        console_output: Whether to output logs to standard stdout stream.

    Returns:
        logging.Logger: Formatted logger instance.
    """
    logger = logging.getLogger(name)
    logger.setLevel(getattr(logging, level.upper(), logging.INFO))

    # Clear existing handlers to prevent duplicate logging
    if logger.hasHandlers():
        logger.handlers.clear()

    formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    if console_output:
        console_handler = logging.StreamHandler(sys.stdout)
        console_handler.setFormatter(formatter)
        logger.addHandler(console_handler)

    if log_file:
        log_file.parent.mkdir(parents=True, exist_ok=True)
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger

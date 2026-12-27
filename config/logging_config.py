"""
Logging configuration for the Adversarial Evaluation Framework.
Provides structured logging to both console and persistent log files.
"""

import logging
import sys
from pathlib import Path
from config.settings import settings


def setup_logger(name: str = "genai_resilience") -> logging.Logger:
    """Configure and return a structured logger instance."""
    settings.ensure_directories()

    logger = logging.getLogger(name)
    if logger.handlers:
        return logger

    level = getattr(logging, settings.LOG_LEVEL, logging.INFO)
    logger.setLevel(level)

    formatter = logging.Formatter(
        fmt="%(asctime)s [%(levelname)s] (%(name)s:%(filename)s:%(lineno)d) - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # File Handler
    try:
        file_handler = logging.FileHandler(settings.LOG_FILE, encoding="utf-8")
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)
    except Exception as e:
        print(f"Warning: Could not initialize file handler for logging: {e}")

    logger.propagate = False
    return logger


logger = setup_logger()

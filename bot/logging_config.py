"""
Logging configuration for the trading bot.

Sets up dual logging:
  - File handler  → logs/trading_bot.log  (DEBUG level, full detail)
  - Console handler → stdout               (INFO level, colored via Rich)
"""

import logging
import os
from pathlib import Path

from rich.logging import RichHandler


def setup_logging(log_dir: str = "logs", log_file: str = "trading_bot.log") -> None:
    """Configure application-wide logging with file and console handlers."""
    # Ensure log directory exists
    log_path = Path(log_dir)
    log_path.mkdir(parents=True, exist_ok=True)

    file_path = log_path / log_file

    # Root logger
    root_logger = logging.getLogger()
    root_logger.setLevel(logging.DEBUG)

    # Avoid adding duplicate handlers on repeated calls
    if root_logger.handlers:
        return

    # ── File Handler (DEBUG) ──────────────────────────────────────────
    file_fmt = logging.Formatter(
        "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )
    file_handler = logging.FileHandler(file_path, encoding="utf-8")
    file_handler.setLevel(logging.DEBUG)
    file_handler.setFormatter(file_fmt)

    # ── Console Handler (INFO, Rich-colored) ──────────────────────────
    console_handler = RichHandler(
        level=logging.INFO,
        rich_tracebacks=True,
        show_time=True,
        show_path=False,
    )

    root_logger.addHandler(file_handler)
    root_logger.addHandler(console_handler)

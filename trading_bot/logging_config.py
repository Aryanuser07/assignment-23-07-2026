import logging
from logging.handlers import RotatingFileHandler
import sys
from pathlib import Path
from trading_bot.config import Config

def setup_logger(name: str = "trading_bot", log_level: str = None) -> logging.Logger:
    """
    Configures structured logging to both a file and standard output.

    :param name: Logger name.
    :param log_level: Logging level override (DEBUG, INFO, WARNING, ERROR).
    :return: Configured Logger instance.
    """
    if log_level is None:
        log_level = Config.LOG_LEVEL

    numeric_level = getattr(logging, log_level.upper(), logging.INFO)
    logger = logging.getLogger(name)
    logger.setLevel(numeric_level)

    # Avoid duplicate handlers if setup_logger is called multiple times
    if logger.handlers:
        return logger

    # Format for logs
    formatter = logging.Formatter(
        "[%(asctime)s] [%(levelname)s] [%(name)s:%(filename)s:%(lineno)d]: %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Ensure log directory exists
    Config.LOG_DIR.mkdir(parents=True, exist_ok=True)

    # File Handler with Rotation (5 MB max per file, keep up to 3 backups)
    file_handler = RotatingFileHandler(
        filename=Config.LOG_FILE,
        maxBytes=5 * 1024 * 1024,
        backupCount=3,
        encoding="utf-8"
    )
    file_handler.setLevel(numeric_level)
    file_handler.setFormatter(formatter)
    logger.addHandler(file_handler)

    # Console Handler
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(numeric_level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    return logger

# Global default logger
logger = setup_logger()

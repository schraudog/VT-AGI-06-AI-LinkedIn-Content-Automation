
import logging
from logging.handlers import RotatingFileHandler
from pathlib import Path


# Store logs in a folder beside this Python file
BASE_DIR = Path(__file__).resolve().parent
LOG_DIR = BASE_DIR / "logs"

LOG_DIR.mkdir(parents=True, exist_ok=True)


def configure_logging():

    formatter = logging.Formatter(
        "%(asctime)s | %(levelname)s | "
        "%(name)s | %(message)s"
    )

    # Display logs in the terminal
    console_handler = logging.StreamHandler()
    console_handler.setFormatter(formatter)

    # Store logs on disk, with automatic rotation
    file_handler = RotatingFileHandler(
        LOG_DIR / "app.log",
        maxBytes=5_000_000,
        backupCount=3,
        encoding="utf-8"
    )
    file_handler.setFormatter(formatter)

    root_logger = logging.getLogger()
    root_logger.setLevel(logging.INFO)

    # Avoid duplicate handlers if configured again
    for handler in root_logger.handlers[:]:
        if getattr(handler, "_finedge_handler", False):
            root_logger.removeHandler(handler)
            handler.close()

    console_handler._finedge_handler = True
    file_handler._finedge_handler = True

    root_logger.addHandler(console_handler)
    root_logger.addHandler(file_handler)

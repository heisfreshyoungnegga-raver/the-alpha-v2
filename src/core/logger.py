import logging
import sys
from logging.handlers import RotatingFileHandler
from pathlib import Path
from typing import Any


class AlphaLogger:
    _instance = None

    def __new__(cls) -> "AlphaLogger":
        if cls._instance is None:
            cls._instance = super().__new__(cls)
        return cls._instance

    def __init__(self) -> None:
        self._initialized: bool = False
        if hasattr(self, "_initialized") and self._initialized:
            return
        self._initialized = True
        self._logger = logging.getLogger("alpha")
        self._logger.setLevel(logging.DEBUG)
        self._logger.handlers.clear()

    def setup(self, level: str = "INFO", log_dir: str | None = None, debug: bool = False) -> None:
        resolved_level = logging.DEBUG if debug else getattr(logging, level.upper(), logging.INFO)
        self._logger.setLevel(resolved_level)

        formatter = logging.Formatter(
            "%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
            datefmt="%Y-%m-%d %H:%M:%S",
        )

        console = logging.StreamHandler(sys.stdout)
        console.setLevel(resolved_level)
        console.setFormatter(formatter)
        self._logger.addHandler(console)

        if log_dir:
            log_path = Path(log_dir).expanduser().resolve()
            log_path.mkdir(parents=True, exist_ok=True)
            file_handler = RotatingFileHandler(
                log_path / "alpha.log",
                maxBytes=10 * 1024 * 1024,
                backupCount=5,
            )
            file_handler.setLevel(logging.DEBUG)
            file_handler.setFormatter(formatter)
            self._logger.addHandler(file_handler)

    def get_logger(self, name: str = "") -> logging.Logger:
        if name:
            return self._logger.getChild(name)
        return self._logger

    def info(self, msg: str, *args: Any, **kwargs: Any) -> None:
        self._logger.info(msg, *args, **kwargs)

    def debug(self, msg: str, *args: Any, **kwargs: Any) -> None:
        self._logger.debug(msg, *args, **kwargs)

    def warning(self, msg: str, *args: Any, **kwargs: Any) -> None:
        self._logger.warning(msg, *args, **kwargs)

    def error(self, msg: str, *args: Any, **kwargs: Any) -> None:
        self._logger.error(msg, *args, **kwargs)

    def critical(self, msg: str, *args: Any, **kwargs: Any) -> None:
        self._logger.critical(msg, *args, **kwargs)

    def exception(self, msg: str, *args: Any, **kwargs: Any) -> None:
        self._logger.exception(msg, *args, **kwargs)


def get_logger(name: str = "") -> logging.Logger:
    return AlphaLogger().get_logger(name)

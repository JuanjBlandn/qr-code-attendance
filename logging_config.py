import logging
import logging.config

from config import config


def configure_logging() -> None:
    logging.config.dictConfig(
        {
            "version": 1,
            "disable_existing_loggers": False,
            "formatters": {
                "standard": {
                    "format": "%(asctime)s | %(levelname)s | %(name)s | %(message)s"
                }
            },
            "handlers": {
                "console": {
                    "class": "logging.StreamHandler",
                    "formatter": "standard",
                    "level": config.LOG_LEVEL,
                }
            },
            "root": {
                "handlers": ["console"],
                "level": config.LOG_LEVEL,
            },
        }
    )

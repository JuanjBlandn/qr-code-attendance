import os
import secrets
from pathlib import Path

from dotenv import load_dotenv


BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")


class AppConfig:
    _instance = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AppConfig, cls).__new__(cls)
            cls._initialize()
        return cls._instance

    @classmethod
    def _initialize(cls) -> None:
        cls.APP_ENV = os.environ.get("APP_ENV", "development").lower()
        cls.IS_PRODUCTION = cls.APP_ENV == "production"

        cls.APP_NAME = os.environ.get("APP_NAME", "Sistema de Asistencia QR")
        cls.APP_VERSION = os.environ.get("APP_VERSION", "1.0.0")

        cls.SECRET_KEY = os.environ.get("SECRET_KEY") or secrets.token_urlsafe(48)
        cls.DATABASE_URL = os.environ.get("DATABASE_URL", "sqlite:///./asistencia_dev.db")

        cls.QR_TOKEN_TTL_SECONDS = int(os.environ.get("QR_TOKEN_TTL_SECONDS", "70"))
        cls.PUBLIC_BASE_URL = os.environ.get("PUBLIC_BASE_URL", "")

        cls.CORS_ALLOWED_ORIGINS = cls._parse_csv(
            os.environ.get("CORS_ALLOWED_ORIGINS", "http://localhost:5000")
        )

        cls.VALID_IP_RANGES = cls._parse_csv(
            os.environ.get(
                "VALID_IP_RANGES",
                "127.0.0.1" \
                "172.20.10.0/24," \
                "192.168.1.0/24," \
                "10.17.26.0/24," \
                "10.161.164.0/24," \
                "10.192.101.0/24," \
                "192.168.100.0/24," \
                "10.160.67.0/24," \
                "10.226.102.0/24,"
                "172.26.196.0/24," \
                "10.115.99.0/24," \
                "192.168.0.0/24," \
                "192.168.137.0/24," \
                "10.143.167.0/24" \
                "192.168.39.0/24"
            )
        )

        cls.LOG_LEVEL = os.environ.get("LOG_LEVEL", "INFO").upper()
        cls.REQUEST_TIMEOUT_SECONDS = int(os.environ.get("REQUEST_TIMEOUT_SECONDS", "20"))
        cls.RATE_LIMIT_PER_MINUTE = os.environ.get("RATE_LIMIT_PER_MINUTE", "120/minute")

        if cls.IS_PRODUCTION:
            if "SECRET_KEY" not in os.environ:
                raise ValueError("SECRET_KEY es obligatorio en producción")
            if "DATABASE_URL" not in os.environ:
                raise ValueError("DATABASE_URL es obligatorio en producción")

    @staticmethod
    def _parse_csv(raw_value: str) -> list[str]:
        return [item.strip() for item in raw_value.split(",") if item.strip()]


config = AppConfig()

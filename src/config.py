"""Настройки приложения."""

import os
from dataclasses import dataclass
from typing import Optional

from dotenv import load_dotenv

# Страны, за воздушным пространством которых ведется наблюдение.
# Выбраны страны без дальних заморских территорий: их ограничивающий
# прямоугольник достаточно компактен.
COUNTRIES: tuple[str, ...] = (
    "Austria",
    "Czechia",
    "Germany",
    "Greece",
    "Italy",
    "Poland",
    "Spain",
    "Sweden",
    "Switzerland",
    "Turkey",
    "United Arab Emirates",
    "United Kingdom",
)

USER_AGENT = "aeroplane-tracker-coursework/1.0"


@dataclass(frozen=True)
class DBConfig:
    """Параметры подключения к PostgreSQL."""

    host: str
    port: int
    name: str
    user: str
    password: str

    def params(self, dbname: Optional[str] = None) -> dict:
        """Возвращает аргументы для psycopg2.connect (можно указать другую БД)."""
        return {
            "host": self.host,
            "port": self.port,
            "dbname": dbname or self.name,
            "user": self.user,
            "password": self.password,
        }


def load_db_config() -> DBConfig:
    """Читает параметры БД из переменных окружения и файла .env."""
    load_dotenv()
    return DBConfig(
        host=os.getenv("DB_HOST", "localhost"),
        port=int(os.getenv("DB_PORT", "5432")),
        name=os.getenv("DB_NAME", "aeroplanes"),
        user=os.getenv("DB_USER", "postgres"),
        password=os.getenv("DB_PASSWORD", ""),
    )


def load_opensky_credentials() -> Optional[tuple[str, str]]:
    """Возвращает (client_id, client_secret) OpenSky или None для анонимного доступа."""
    load_dotenv()
    client_id = os.getenv("OPENSKY_CLIENT_ID")
    client_secret = os.getenv("OPENSKY_CLIENT_SECRET")
    if client_id and client_secret:
        return client_id, client_secret
    return None

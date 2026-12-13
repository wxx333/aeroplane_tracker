"""Создание базы данных и таблиц."""

import psycopg2
from psycopg2 import sql

from src.config import DBConfig

TABLES_SQL = """
CREATE TABLE IF NOT EXISTS countries (
    country_id SERIAL PRIMARY KEY,
    name       VARCHAR(100) NOT NULL UNIQUE,
    min_lat    DOUBLE PRECISION NOT NULL,
    max_lat    DOUBLE PRECISION NOT NULL,
    min_lon    DOUBLE PRECISION NOT NULL,
    max_lon    DOUBLE PRECISION NOT NULL
);

CREATE TABLE IF NOT EXISTS aeroplanes (
    icao24         VARCHAR(6) PRIMARY KEY,
    callsign       VARCHAR(8),
    origin_country VARCHAR(100) NOT NULL,
    longitude      DOUBLE PRECISION,
    latitude       DOUBLE PRECISION,
    altitude       DOUBLE PRECISION,
    on_ground      BOOLEAN NOT NULL,
    velocity       DOUBLE PRECISION,
    true_track     DOUBLE PRECISION,
    vertical_rate  DOUBLE PRECISION
);

-- Прямоугольники соседних стран пересекаются, поэтому связь "многие ко многим".
CREATE TABLE IF NOT EXISTS airspace (
    country_id INTEGER NOT NULL REFERENCES countries (country_id) ON DELETE CASCADE,
    icao24     VARCHAR(6) NOT NULL REFERENCES aeroplanes (icao24) ON DELETE CASCADE,
    PRIMARY KEY (country_id, icao24)
);
"""


class SchemaCreator:
    """Создает базу данных и таблицы проекта."""

    def __init__(self, config: DBConfig) -> None:
        """Сохраняет параметры подключения."""
        self._config = config

    def create_database(self) -> None:
        """Создает базу данных, если ее еще нет."""
        connection = psycopg2.connect(**self._config.params(dbname="postgres"))
        try:
            # CREATE DATABASE нельзя выполнять внутри транзакции.
            connection.autocommit = True
            with connection.cursor() as cursor:
                cursor.execute("SELECT 1 FROM pg_database WHERE datname = %s", (self._config.name,))
                if cursor.fetchone() is None:
                    cursor.execute(sql.SQL("CREATE DATABASE {}").format(sql.Identifier(self._config.name)))
        finally:
            connection.close()

    def create_tables(self) -> None:
        """Создает таблицы countries, aeroplanes и airspace."""
        connection = psycopg2.connect(**self._config.params())
        try:
            with connection, connection.cursor() as cursor:
                cursor.execute(TABLES_SQL)
        finally:
            connection.close()

"""Заполнение таблиц данными."""

from dataclasses import asdict, astuple

import psycopg2
from psycopg2.extras import execute_values

from src.config import DBConfig
from src.services import Snapshot


class DataLoader:
    """Записывает собранные данные в таблицы."""

    def __init__(self, config: DBConfig) -> None:
        """Сохраняет параметры подключения."""
        self._config = config

    def load(self, snapshot: Snapshot) -> None:
        """Заменяет содержимое таблиц новым снимком в одной транзакции."""
        # Самолет из нескольких стран сохраняется в aeroplanes один раз.
        aeroplanes = {plane.icao24: plane for _, planes in snapshot for plane in planes}

        connection = psycopg2.connect(**self._config.params())
        try:
            with connection, connection.cursor() as cursor:
                cursor.execute("TRUNCATE airspace, aeroplanes, countries RESTART IDENTITY")
                if aeroplanes:
                    columns = ", ".join(asdict(next(iter(aeroplanes.values()))))
                    execute_values(
                        cursor,
                        f"INSERT INTO aeroplanes ({columns}) VALUES %s",
                        [astuple(plane) for plane in aeroplanes.values()],
                    )
                for country, planes in snapshot:
                    cursor.execute(
                        "INSERT INTO countries (name, min_lat, max_lat, min_lon, max_lon) "
                        "VALUES (%s, %s, %s, %s, %s) RETURNING country_id",
                        astuple(country),
                    )
                    country_id = cursor.fetchone()[0]
                    execute_values(
                        cursor,
                        "INSERT INTO airspace (country_id, icao24) VALUES %s ON CONFLICT DO NOTHING",
                        [(country_id, plane.icao24) for plane in planes],
                    )
        finally:
            connection.close()

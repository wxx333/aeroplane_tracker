"""Запросы к данным в БД."""

from typing import Any, Optional

import psycopg2
from psycopg2.extras import RealDictCursor

from src.config import DBConfig

# Общая часть запросов, возвращающих полную информацию о самолетах.
SELECT_AEROPLANES = """
SELECT a.icao24,
       a.callsign,
       a.origin_country,
       a.longitude,
       a.latitude,
       a.altitude,
       a.on_ground,
       a.velocity,
       a.true_track,
       a.vertical_rate,
       STRING_AGG(c.name, ', ' ORDER BY c.name) AS airspaces
FROM aeroplanes AS a
JOIN airspace AS s ON s.icao24 = a.icao24
JOIN countries AS c ON c.country_id = s.country_id
"""


class DBManager:
    """Подключается к PostgreSQL и читает данные о странах и самолетах."""

    def __init__(self, config: DBConfig) -> None:
        """Открывает соединение с базой данных."""
        self._connection = psycopg2.connect(**config.params())
        self._connection.autocommit = True

    def close(self) -> None:
        """Закрывает соединение."""
        self._connection.close()

    def __enter__(self) -> "DBManager":
        """Позволяет использовать объект в блоке with."""
        return self

    def __exit__(self, *args: object) -> None:
        """Закрывает соединение при выходе из блока with."""
        self.close()

    def _fetch(self, query: str, params: tuple = ()) -> list[dict[str, Any]]:
        """Выполняет запрос и возвращает строки в виде словарей."""
        with self._connection.cursor(cursor_factory=RealDictCursor) as cursor:
            cursor.execute(query, params)
            return [dict(row) for row in cursor.fetchall()]

    def get_countries_and_aeroplanes_count(self) -> list[dict[str, Any]]:
        """Возвращает все страны и количество самолетов в их воздушных пространствах."""
        return self._fetch(
            """
            SELECT c.name AS country, COUNT(s.icao24) AS aeroplanes_count
            FROM countries AS c
            LEFT JOIN airspace AS s ON s.country_id = c.country_id
            GROUP BY c.country_id, c.name
            ORDER BY aeroplanes_count DESC, c.name
            """
        )

    def get_all_aeroplanes(self) -> list[dict[str, Any]]:
        """Возвращает список всех воздушных судов."""
        return self._fetch(SELECT_AEROPLANES + "GROUP BY a.icao24 ORDER BY a.callsign, a.icao24")

    def get_avg_speed(self) -> Optional[float]:
        """Возвращает среднюю скорость самолетов в м/с или None, если данных нет."""
        return self._fetch("SELECT AVG(velocity) AS avg_speed FROM aeroplanes")[0]["avg_speed"]

    def get_aeroplanes_with_higher_speed(self) -> list[dict[str, Any]]:
        """Возвращает самолеты, скорость которых выше средней."""
        return self._fetch(
            SELECT_AEROPLANES
            + """
            WHERE a.velocity > (SELECT AVG(velocity) FROM aeroplanes)
            GROUP BY a.icao24
            ORDER BY a.velocity DESC, a.icao24
            """
        )

    def get_aeroplanes_with_keyword(self, keyword: str) -> list[dict[str, Any]]:
        """Возвращает самолеты, позывной которых содержит keyword (без учета регистра)."""
        keyword = keyword.strip()
        if not keyword:
            return []
        # Символы % и _ должны искаться буквально, а не как шаблоны LIKE.
        escaped = keyword.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_")
        return self._fetch(
            SELECT_AEROPLANES + "WHERE a.callsign ILIKE %s GROUP BY a.icao24 ORDER BY a.callsign, a.icao24",
            (f"%{escaped}%",),
        )

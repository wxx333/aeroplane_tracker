"""Клиент API Nominatim (OpenStreetMap)."""

import time
from typing import Optional

import requests

from src.api.base import APIError, BaseAPIClient, CountrySource
from src.config import USER_AGENT
from src.models import Country


class NominatimClient(BaseAPIClient, CountrySource):
    """Получает координаты стран, не чаще одного запроса в секунду."""

    URL = "https://nominatim.openstreetmap.org/search"
    MIN_INTERVAL = 1.1

    def __init__(self, session: Optional[requests.Session] = None) -> None:
        """Инициализирует клиент."""
        super().__init__(session)
        self._last_request = 0.0

    def get_country(self, name: str) -> Country:
        """Возвращает ограничивающий прямоугольник страны по ее названию."""
        pause = self.MIN_INTERVAL - (time.monotonic() - self._last_request)
        if pause > 0:
            time.sleep(pause)
        self._last_request = time.monotonic()

        data = self._request_json(
            "GET",
            self.URL,
            params={"country": name, "format": "jsonv2", "limit": 1},
            headers={"User-Agent": USER_AGENT},
        )
        if not data:
            raise APIError(f"Страна не найдена: {name}")

        # Порядок значений в ответе: юг, север, запад, восток (строки).
        min_lat, max_lat, min_lon, max_lon = map(float, data[0]["boundingbox"])
        return Country(name, min_lat, max_lat, min_lon, max_lon)

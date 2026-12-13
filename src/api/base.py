"""Абстракции источников данных."""

from abc import ABC, abstractmethod
from typing import Any, Optional

import requests

from src.models import Aeroplane, Country


class APIError(Exception):
    """Ошибка при обращении к внешнему API."""


class BaseAPIClient:
    """Общая логика HTTP-запросов."""

    def __init__(self, session: Optional[requests.Session] = None, timeout: float = 30) -> None:
        """Сохраняет HTTP-сессию и таймаут запросов."""
        self._session = session or requests.Session()
        self._timeout = timeout

    def _request_json(self, method: str, url: str, **kwargs: Any) -> Any:
        """Выполняет запрос и возвращает разобранный JSON."""
        try:
            response = self._session.request(method, url, timeout=self._timeout, **kwargs)
            if response.status_code == 429:
                wait = response.headers.get("X-Rate-Limit-Retry-After-Seconds", "неизвестно")
                raise APIError(f"Превышен лимит запросов. Повторить через (секунд): {wait}")
            response.raise_for_status()
            return response.json()
        except (requests.RequestException, ValueError) as error:
            raise APIError(f"Ошибка запроса к {url}: {error}") from error


class CountrySource(ABC):
    """Источник географических данных о странах."""

    @abstractmethod
    def get_country(self, name: str) -> Country:
        """Возвращает страну с ее координатами."""


class AeroplaneSource(ABC):
    """Источник данных о воздушных судах."""

    @abstractmethod
    def get_aeroplanes(self, country: Country) -> list[Aeroplane]:
        """Возвращает самолеты в воздушном пространстве страны."""

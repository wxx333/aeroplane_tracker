"""Сбор данных из внешних источников."""

from collections.abc import Iterable

from src.api.base import AeroplaneSource, APIError, CountrySource
from src.models import Aeroplane, Country

Snapshot = list[tuple[Country, list[Aeroplane]]]


class DataCollector:
    """Объединяет данные о странах и самолетах."""

    def __init__(self, countries: CountrySource, aeroplanes: AeroplaneSource) -> None:
        """Принимает источники данных через их абстракции."""
        self._countries = countries
        self._aeroplanes = aeroplanes

    def collect(self, names: Iterable[str]) -> tuple[Snapshot, list[str]]:
        """Возвращает данные по странам и список сообщений об ошибках."""
        snapshot: Snapshot = []
        errors: list[str] = []
        for name in names:
            try:
                country = self._countries.get_country(name)
                snapshot.append((country, self._aeroplanes.get_aeroplanes(country)))
            except APIError as error:
                errors.append(f"{name}: {error}")
        return snapshot, errors

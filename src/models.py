"""Модели предметной области."""

from dataclasses import dataclass
from typing import Optional


@dataclass(frozen=True)
class Country:
    """Страна и прямоугольник координат, описывающий ее территорию."""

    name: str
    min_lat: float
    max_lat: float
    min_lon: float
    max_lon: float


@dataclass(frozen=True)
class Aeroplane:
    """Состояние воздушного судна на момент запроса.

    Скорость и вертикальная скорость указаны в м/с, высота в метрах.
    """

    icao24: str
    callsign: Optional[str]
    origin_country: str
    longitude: Optional[float]
    latitude: Optional[float]
    altitude: Optional[float]
    on_ground: bool
    velocity: Optional[float]
    true_track: Optional[float]
    vertical_rate: Optional[float]

    @classmethod
    def from_state_vector(cls, state: list) -> "Aeroplane":
        """Создает объект из вектора состояния OpenSky (список полей по порядку)."""
        callsign = (state[1] or "").strip()
        return cls(
            icao24=state[0],
            callsign=callsign or None,
            origin_country=state[2],
            longitude=state[5],
            latitude=state[6],
            altitude=state[7],
            on_ground=bool(state[8]),
            velocity=state[9],
            true_track=state[10],
            vertical_rate=state[11],
        )

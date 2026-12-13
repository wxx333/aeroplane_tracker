"""Тесты клиентов API на подставных ответах."""

from typing import Any
from unittest.mock import MagicMock

import pytest
import requests

from src.api.base import APIError
from src.api.nominatim import NominatimClient
from src.api.opensky import OpenSkyClient
from src.models import Country
from src.services import DataCollector

GERMANY = Country("Germany", 47.27, 55.1, 5.87, 15.04)


def session_with(payload: Any, status: int = 200) -> MagicMock:
    """Создает подставную HTTP-сессию с заданным ответом."""
    session = MagicMock(spec=requests.Session)
    session.request.return_value = MagicMock(status_code=status, headers={}, json=lambda: payload)
    return session


def state(icao24: str, on_ground: bool) -> list:
    """Создает вектор состояния в формате OpenSky."""
    return [icao24, "DLH1    ", "Germany", 1, 1, 10.0, 50.0, 1000.0, on_ground, 200.0, 90.0, 0.0,
            None, 1010.0, None, False, 0]


def test_country_bounding_box() -> None:
    """Координаты страны берутся из boundingbox в правильном порядке."""
    session = session_with([{"boundingbox": ["47.27", "55.1", "5.87", "15.04"]}])
    assert NominatimClient(session).get_country("Germany") == GERMANY


def test_unknown_country() -> None:
    """Пустой ответ означает, что страна не найдена."""
    with pytest.raises(APIError):
        NominatimClient(session_with([])).get_country("Nowhere")


def test_only_airborne_aeroplanes() -> None:
    """Самолеты на земле отбрасываются, пробелы в позывном удаляются."""
    session = session_with({"states": [state("aaa111", False), state("bbb222", True)]})
    planes = OpenSkyClient(session=session).get_aeroplanes(GERMANY)
    assert [(p.icao24, p.callsign, p.velocity) for p in planes] == [("aaa111", "DLH1", 200.0)]


def test_empty_airspace() -> None:
    """Ответ states=null дает пустой список."""
    assert OpenSkyClient(session=session_with({"states": None})).get_aeroplanes(GERMANY) == []


def test_token_is_sent() -> None:
    """С учетными данными запрос уходит с Bearer-токеном."""
    session = session_with({"access_token": "abc", "states": []})
    OpenSkyClient(("id", "secret"), session).get_aeroplanes(GERMANY)
    assert session.request.call_args.kwargs["headers"] == {"Authorization": "Bearer abc"}


def test_rate_limit_is_collected_as_error() -> None:
    """Ответ 429 не прерывает сбор, а попадает в список ошибок."""
    countries = MagicMock()
    countries.get_country.return_value = GERMANY
    collector = DataCollector(countries, OpenSkyClient(session=session_with({}, status=429)))
    snapshot, errors = collector.collect(["Germany"])
    assert snapshot == []
    assert "лимит" in errors[0]

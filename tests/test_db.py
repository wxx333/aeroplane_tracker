"""Тесты загрузки данных и методов DBManager на настоящем PostgreSQL."""

from collections.abc import Iterator
from dataclasses import replace
from typing import Optional

import psycopg2
import pytest

from src.config import load_db_config
from src.db.db_manager import DBManager
from src.db.loader import DataLoader
from src.db.schema import SchemaCreator
from src.models import Aeroplane, Country


def plane(icao24: str, callsign: Optional[str], velocity: Optional[float]) -> Aeroplane:
    """Создает тестовый самолет."""
    return Aeroplane(icao24, callsign, "Canada", 10.0, 50.0, 1000.0, False, velocity, 90.0, 0.0)


@pytest.fixture(scope="module")
def manager() -> Iterator[DBManager]:
    """Создает тестовую БД, заполняет ее и возвращает DBManager."""
    config = replace(load_db_config(), name="aeroplanes_test")
    schema = SchemaCreator(config)
    try:
        schema.create_database()
    except psycopg2.OperationalError:
        pytest.skip("PostgreSQL недоступен")
    schema.create_tables()

    shared = plane("a1", "ACA123", 100.0)
    snapshot = [
        (Country("Austria", 46, 49, 9, 17), [shared, plane("a2", "DLH9", 300.0)]),
        (Country("Germany", 47, 55, 5, 15), [shared, plane("a3", None, None)]),
        (Country("Sweden", 55, 69, 10, 24), []),
    ]
    loader = DataLoader(config)
    loader.load(snapshot)
    loader.load(snapshot)  # повторная загрузка не должна создавать дубликаты
    with DBManager(config) as db_manager:
        yield db_manager


def test_countries_count(manager: DBManager) -> None:
    """Учитываются все страны, в том числе без самолетов."""
    rows = manager.get_countries_and_aeroplanes_count()
    assert {r["country"]: r["aeroplanes_count"] for r in rows} == {"Austria": 2, "Germany": 2, "Sweden": 0}


def test_all_aeroplanes(manager: DBManager) -> None:
    """Каждый самолет выводится один раз со всеми странами."""
    rows = {r["icao24"]: r for r in manager.get_all_aeroplanes()}
    assert len(rows) == 3
    assert rows["a1"]["airspaces"] == "Austria, Germany"


def test_avg_speed(manager: DBManager) -> None:
    """Общий для двух стран самолет учитывается один раз, NULL не учитывается."""
    assert manager.get_avg_speed() == pytest.approx(200.0)


def test_higher_speed(manager: DBManager) -> None:
    """Возвращаются только самолеты быстрее среднего."""
    assert [r["icao24"] for r in manager.get_aeroplanes_with_higher_speed()] == ["a2"]


@pytest.mark.parametrize("keyword, expected", [("ACA", ["a1"]), ("aca", ["a1"]), ("%", []), ("_", []), ("", [])])
def test_keyword(manager: DBManager, keyword: str, expected: list[str]) -> None:
    """Поиск не зависит от регистра и не трактует спецсимволы как шаблоны."""
    assert [r["icao24"] for r in manager.get_aeroplanes_with_keyword(keyword)] == expected

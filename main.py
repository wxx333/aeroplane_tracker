"""Точка входа: загружает данные в БД и запускает меню."""

import sys

import psycopg2

from src.api.nominatim import NominatimClient
from src.api.opensky import OpenSkyClient
from src.config import COUNTRIES, DBConfig, load_db_config, load_opensky_credentials
from src.db.db_manager import DBManager
from src.db.loader import DataLoader
from src.db.schema import SchemaCreator
from src.interface import run_menu
from src.services import DataCollector


def update_data(config: DBConfig) -> None:
    """Получает свежие данные из API и сохраняет их в БД."""
    print("Получаем данные, это займет около минуты...")
    collector = DataCollector(NominatimClient(), OpenSkyClient(load_opensky_credentials()))
    snapshot, errors = collector.collect(COUNTRIES)
    for error in errors:
        print(f"Пропущено: {error}")
    if not snapshot:
        print("Новые данные не получены, в БД остаются прежние.")
        return
    DataLoader(config).load(snapshot)
    print(f"Загружено стран: {len(snapshot)}")


def main() -> None:
    """Готовит БД, обновляет данные и запускает меню."""
    config = load_db_config()
    try:
        schema = SchemaCreator(config)
        schema.create_database()
        schema.create_tables()
        update_data(config)
        with DBManager(config) as manager:
            run_menu(manager)
    except psycopg2.OperationalError as error:
        sys.exit(f"Не удалось подключиться к PostgreSQL. Проверьте .env.\n{error}")
    except (KeyboardInterrupt, EOFError):
        print()


if __name__ == "__main__":
    main()

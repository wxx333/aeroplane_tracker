"""Консольный интерфейс пользователя."""

from typing import Any, Optional

from src.db.db_manager import DBManager

MENU = """
1 - страны и количество самолетов
2 - все самолеты
3 - средняя скорость
4 - самолеты со скоростью выше средней
5 - поиск по позывному
0 - выход
"""


def _number(value: Optional[float]) -> str:
    """Форматирует число, заменяя отсутствующее значение прочерком."""
    return "-" if value is None else f"{value:.1f}"


def format_aeroplane(plane: dict[str, Any]) -> str:
    """Возвращает описание самолета одной строкой."""
    return (
        f"{plane['callsign'] or '-':<8} | icao24: {plane['icao24']} | "
        f"регистрация: {plane['origin_country']} | над: {plane['airspaces']} | "
        f"скорость: {_number(plane['velocity'])} м/с | высота: {_number(plane['altitude'])} м | "
        f"верт. скорость: {_number(plane['vertical_rate'])} м/с | курс: {_number(plane['true_track'])}° | "
        f"координаты: {plane['latitude']}, {plane['longitude']} | "
        f"{'на земле' if plane['on_ground'] else 'в воздухе'}"
    )


def print_aeroplanes(planes: list[dict[str, Any]]) -> None:
    """Выводит список самолетов и их количество."""
    for plane in planes:
        print(format_aeroplane(plane))
    print(f"Всего: {len(planes)}")


def run_menu(manager: DBManager) -> None:
    """Обрабатывает выбор пользователя, пока он не решит выйти."""
    while True:
        print(MENU)
        choice = input("Выберите пункт: ").strip()
        if choice == "1":
            for row in manager.get_countries_and_aeroplanes_count():
                print(f"{row['country']}: {row['aeroplanes_count']}")
        elif choice == "2":
            print_aeroplanes(manager.get_all_aeroplanes())
        elif choice == "3":
            speed = manager.get_avg_speed()
            if speed is None:
                print("Нет данных о скорости.")
            else:
                print(f"Средняя скорость: {speed:.1f} м/с ({speed * 3.6:.0f} км/ч)")
        elif choice == "4":
            print_aeroplanes(manager.get_aeroplanes_with_higher_speed())
        elif choice == "5":
            keyword = input("Часть позывного (например, DLH): ")
            print_aeroplanes(manager.get_aeroplanes_with_keyword(keyword))
        elif choice == "0":
            return
        else:
            print("Нет такого пункта.")

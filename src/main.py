"""
Главный модуль программы для отслеживания самолетов.

Объединяет все компоненты системы:
    - FlightAPI для получения данных из внешних сервисов (Nominatim, OpenSky).
    - Aeroplane для представления данных о самолетах.
    - JSONStorage для сохранения данных в файл.
    - user_interaction() для интерактивного взаимодействия с пользователем
      через консоль.

Точка входа программы — блок if __name__ == "__main__".
"""

import os
import sys
from typing import List

# Добавляем корень проекта в путь для импортов
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.api_client import FlightAPI
from src.models import Aeroplane
from src.storage import JSONStorage


def print_aeroplanes(aeroplanes: List[Aeroplane]) -> None:
    """
    Выводит список самолетов в консоль в человекочитаемом формате.

    Args:
        aeroplanes (List[Aeroplane]): Список объектов самолетов для вывода.
    """
    if not aeroplanes:
        print("Самолеты не найдены.")
        return
    print(f"\nНайдено самолетов: {len(aeroplanes)}")
    print("-" * 60)
    for plane in aeroplanes:
        print(plane)
    print("-" * 60)


def user_interaction() -> None:
    """
    Главная функция взаимодействия с пользователем через консоль.

    Реализует следующий функционал:
        1. Запрос названия страны и получение данных о самолетах
           в её воздушном пространстве через API.
        2. Вывод ТОП-N самолетов по высоте полета (сортировка DESC).
        3. Фильтрация самолетов по стране регистрации.

    Raises:
        KeyboardInterrupt: При прерывании программы пользователем (Ctrl+C).
    """
    api: FlightAPI = FlightAPI()

    # Вычисляем абсолютный путь к JSON-файлу в корне проекта (не в src/)
    project_root: str = os.path.dirname(os.path.abspath(__file__))
    data_dir: str = os.path.join(project_root, "data")
    json_filepath: str = os.path.join(data_dir, "aeroplanes.json")

    storage: JSONStorage = JSONStorage(filepath=json_filepath)

    print("=== Добро пожаловать в систему отслеживания самолетов ===")
    print(f"📁 Файл JSON будет сохранен по пути: {json_filepath}")

    # 1. Ввод страны и получение данных
    while True:
        country: str = input(
            "\nВведите название страны (на английском, например, Spain, Germany) "
            "или 'exit' для выхода: "
        ).strip()
        if country.lower() == 'exit':
            print("Выход из программы.")
            return

        if not country:
            print("Название страны не может быть пустым.")
            continue

        print(f"🔍 Поиск координат для страны: {country}...")
        bbox = api.get_country_bbox(country)

        if not bbox:
            print("❌ Не удалось получить данные для этой страны. Проверьте название.")
            continue

        print("📡 Запрос данных о самолетах в воздушном пространстве... "
              "(это может занять несколько секунд)")
        raw_aeroplanes = api.get_aeroplanes_in_bbox(bbox)

        if not raw_aeroplanes:
            print("⚠️ В данном воздушном пространстве самолетов не обнаружено.")
            continue

        print(f"📥 Получено {len(raw_aeroplanes)} самолетов от API.")
        aeroplane_objects: List[Aeroplane] = [
            Aeroplane.from_dict(data) for data in raw_aeroplanes
        ]

        print("💾 Сохраняю данные в JSON-файл...")
        saved_count: int = storage.add_batch(aeroplane_objects)
        print(f"✅ Сохранено новых записей: {saved_count}")

        # Проверяем, что файл действительно содержит данные
        all_saved: List[Aeroplane] = storage.get_all()
        print(f"📊 Всего в файле сейчас: {len(all_saved)} самолетов")

        if len(all_saved) == 0:
            print("❌ ОШИБКА: Файл пустой после сохранения! "
                  "Проверьте права доступа к папке data/")
        else:
            print(f"✅ УСПЕХ! Файл {json_filepath} содержит данные.")
        break

    # 2. Топ N по высоте
    while True:
        try:
            top_n_str: str = input(
                "\nВведите количество самолетов для вывода в топ N по высоте "
                "(или 'skip'): "
            ).strip()
            if top_n_str.lower() == 'skip':
                break
            top_n: int = int(top_n_str)
            if top_n <= 0:
                print("Число должно быть больше 0.")
                continue

            all_planes: List[Aeroplane] = storage.get_all()
            if not all_planes:
                print("⚠️ В хранилище нет данных. Сначала получите самолеты.")
                break

            # Сортировка по убыванию (DESC) по высоте
            sorted_planes: List[Aeroplane] = sorted(all_planes, reverse=True)
            top_planes: List[Aeroplane] = sorted_planes[:top_n]

            print(f"\n--- ТОП {top_n} самолетов по высоте ---")
            print_aeroplanes(top_planes)
            break
        except ValueError:
            print("Ошибка: введите корректное целое число.")

    # 3. Фильтрация по стране регистрации
    while True:
        filter_country: str = input(
            "\nВведите страну регистрации для фильтрации (или 'skip'): "
        ).strip()
        if filter_country.lower() == 'skip':
            break

        all_planes = storage.get_all()
        try:
            filtered_planes: List[Aeroplane] = [
                p for p in all_planes if filter_country.lower() in p.country.lower()
            ]
            print(f"\n--- Самолеты, зарегистрированные в '{filter_country}' ---")
            print_aeroplanes(filtered_planes)
            break
        except (AttributeError, TypeError):
            print("Произошла ошибка при фильтрации: неверный формат данных.")


if __name__ == "__main__":
    try:
        user_interaction()
    except KeyboardInterrupt:
        print("\nПрограмма завершена пользователем.")
    except (ValueError, TypeError, AttributeError, IOError, OSError) as err:
        print(f"Критическая ошибка: {err}")
    except (ConnectionError, TimeoutError):
        print("Ошибка соединения с сервером.")
    except (KeyError, IndexError):
        print("Ошибка обработки данных.")

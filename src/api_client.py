"""
Модуль для работы с внешними API.

Содержит абстрактный базовый класс BaseAPI и его реализацию FlightAPI,
который взаимодействует с двумя сервисами:
    - nominatim.openstreetmap.org — для получения географических координат стран.
    - opensky-network.org — для получения информации о самолетах
      в заданном воздушном пространстве.
"""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

import requests


class BaseAPI(ABC):
    """
    Абстрактный базовый класс для работы с API.

    Определяет контракт для всех классов, работающих с внешними сервисами
    для получения координат стран и информации о самолетах.
    """

    @abstractmethod
    def get_country_bbox(self, country_name: str) -> Optional[List[float]]:
        """
        Получает ограничивающий прямоугольник (bounding box) страны.

        Args:
            country_name (str): Название страны на английском языке.

        Returns:
            Optional[List[float]]: Список из 4 чисел [south, north, west, east]
                                   или None, если страна не найдена.
        """
        pass

    @abstractmethod
    def get_aeroplanes_in_bbox(self, bbox: List[float]) -> List[Dict[str, Any]]:
        """
        Получает информацию о самолетах в заданном прямоугольнике через OpenSky API.

        Args:
            bbox (List[float]): Ограничивающий прямоугольник [south, north, west, east].

        Returns:
            List[Dict[str, Any]]: Список словарей с данными о самолетах.
        """
        lamin, lamax, lomin, lomax = bbox
        url: str = "https://opensky-network.org/api/states/all"
        params: Dict[str, float] = {
            'lamin': lamin,
            'lomin': lomin,
            'lamax': lamax,
            'lomax': lomax
        }

        try:
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            data: Dict[str, Any] = response.json()

            aeroplanes: List[Dict[str, Any]] = []
            # Используем [] вместо .get() с явной проверкой
            if 'states' in data and data['states']:
                states: List[List[Any]] = data['states']
                for state in states:
                    # Проверяем длину списка перед обращением по индексам
                    if len(state) >= 8:
                        aeroplane_data: Dict[str, Any] = {
                            "callsign": state[1].strip() if state[1] else "UNKNOWN",
                            "country": state[2] if state[2] else "UNKNOWN",
                            "speed": float(state[5]) if state[5] is not None else 0.0,
                            "altitude": float(state[7]) if state[7] is not None else 0.0
                        }
                        aeroplanes.append(aeroplane_data)
            return aeroplanes

        except requests.exceptions.RequestException as e:
            print(f"Ошибка при запросе к OpenSky: {e}")
            return []
        except (ValueError, KeyError, TypeError) as e:
            print(f"Ошибка парсинга данных OpenSky: {e}")
            return []


class FlightAPI(BaseAPI):
    """
    Реализация API для работы с сервисами Nominatim и OpenSky Network.

    Атрибуты:
        headers (dict): Заголовки HTTP-запросов, включая обязательный User-Agent
                        для Nominatim API.
    """

    def __init__(self) -> None:
        """
        Инициализирует клиент API с заголовками обычного браузера
        для обхода базовых защитных фильтров Nominatim.
        """
        self.headers: Dict[str, str] = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'application/json',
            'Accept-Language': 'ru-RU,ru;q=0.9,en-US;q=0.8,en;q=0.7'
        }

    def get_country_bbox(self, country_name: str) -> Optional[List[float]]:
        """
        Получает ограничивающий прямоугольник страны через Nominatim API.

        Args:
            country_name (str): Название страны на английском языке (например, 'Spain').

        Returns:
            Optional[List[float]]: Список [south, north, west, east] в виде float,
                                   или None при ошибке.
        """
        url: str = "https://nominatim.openstreetmap.org/search"
        params: Dict[str, Any] = {
            'q': country_name,
            'format': 'json',
            'limit': 1
        }
        try:
            response = requests.get(url, params=params, headers=self.headers, timeout=10)
            response.raise_for_status()
            data: List[Dict[str, Any]] = response.json()

            if data and 'boundingbox' in data[0]:
                bbox_str: List[str] = data[0]['boundingbox']  # Используем [] вместо .get()
                return [float(coord) for coord in bbox_str]
            return None

        except requests.exceptions.RequestException as e:
            print(f"Ошибка при запросе к Nominatim: {e}")
            return None
        except (ValueError, KeyError, IndexError) as e:
            print(f"Ошибка парсинга данных Nominatim: {e}")
            return None

    def get_aeroplanes_in_bbox(self, bbox: List[float]) -> List[Dict[str, Any]]:
        """
        Получает информацию о самолетах в заданном прямоугольнике через OpenSky API.

        Args:
            bbox (List[float]): Ограничивающий прямоугольник [south, north, west, east].

        Returns:
            List[Dict[str, Any]]: Список словарей вида:
                {
                    "callsign": str,
                    "country": str,
                    "speed": float,
                    "altitude": float
                }
                Возвращает пустой список при ошибке или отсутствии данных.

        Note:
            OpenSky API возвращает данные в виде списка списков (не словарей).
            Индексы: 1 — callsign, 2 — страна, 5 — скорость, 7 — высота.
        """
        lamin, lamax, lomin, lomax = bbox
        url: str = "https://opensky-network.org/api/states/all"
        params: Dict[str, float] = {
            'lamin': lamin,
            'lomin': lomin,
            'lamax': lamax,
            'lomax': lomax
        }

        try:
            response = requests.get(url, params=params, timeout=15)
            response.raise_for_status()
            data: Dict[str, Any] = response.json()

            aeroplanes: List[Dict[str, Any]] = []
            states: List[List[Any]] = data.get('states', [])
            for state in states:
                aeroplane_data: Dict[str, Any] = {
                    "callsign": state[1].strip() if state[1] else "UNKNOWN",
                    "country": state[2] if state[2] else "UNKNOWN",
                    "speed": float(state[5]) if state[5] is not None else 0.0,
                    "altitude": float(state[7]) if state[7] is not None else 0.0
                }
                aeroplanes.append(aeroplane_data)
            return aeroplanes

        except requests.exceptions.RequestException as e:
            print(f"Ошибка при запросе к OpenSky: {e}")
            return []
        except (ValueError, KeyError, TypeError) as e:
            print(f"Ошибка парсинга данных OpenSky: {e}")
            return []

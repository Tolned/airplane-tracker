"""
Модуль для работы с моделью самолета.

Содержит класс Aeroplane, который представляет собой структуру данных
для хранения информации о самолете: позывной, страна регистрации,
скорость и высота полета. Поддерживает валидацию данных, сравнение
самолетов между собой и преобразование в/из словаря для работы с JSON.
"""

from typing import Any, Dict, Optional


class Aeroplane:
    """
    Класс, представляющий модель самолета.

    Атрибуты:
        callsign (str): Позывной самолета (например, 'UAL1621').
        country (str): Страна регистрации самолета.
        speed (float): Скорость полета в метрах в секунду.
        altitude (float): Высота полета в метрах.

    Пример:
        >>> plane = Aeroplane("UAL1621", "United States", 268.79, 10203.18)
        >>> print(plane.callsign)
        UAL1621
    """

    def __init__(self, callsign: str, country: str, speed: float, altitude: float) -> None:
        """
        Инициализирует объект самолета с валидацией входных данных.

        Args:
            :param callsign (str): Позывной самолета. Не может быть пустой строкой.
            :param country (str): Страна регистрации. Не может быть пустой строкой.
            :param speed (float): Скорость полета. При None заменяется на 0.0.
            :param altitude (float): Высота полета. При None заменяется на 0.0.

        Raises:
            ValueError: Если callsign или country не являются непустыми строками,
                        либо если speed/altitude невозможно преобразовать в число.
        """
        self.callsign = self._validate_str(callsign, "Callsign")
        self.country = self._validate_str(country, "Country")
        self.speed = self._validate_float(speed, "Speed")
        self.altitude = self._validate_float(altitude, "Altitude")

    @staticmethod
    def _validate_str(value: str, field_name: str) -> str:
        """
        Валидирует строковое значение.

        Args:
            :param value (str): Значение для проверки.
            :param field_name (str): Название поля для сообщения об ошибке.

        Returns:
            str: Очищенная от пробелов строка.

        Raises:
            ValueError: Если значение не является строкой или является пустым.
        """
        if not isinstance(value, str) or not value.strip():
            raise ValueError(f"{field_name} must be a non-empty string.")
        return value.strip()

    @staticmethod
    def _validate_float(value: Optional[float], field_name: str) -> float:
        """
        Валидирует числовое значение (скорость или высоту).

        Args:
            :param value (Optional[float]): Значение для проверки. Может быть None.
            :param field_name (str): Название поля для сообщения об ошибке.

        Returns:
            float: Валидное числовое значение. Если value равно None, возвращается 0.0.

        Raises:
            ValueError: Если значение невозможно преобразовать в float.
        """
        if value is None:
            return 0.0
        try:
            return float(value)
        except (TypeError, ValueError):
            raise ValueError(f"{field_name} must be a valid number.")

    def is_higher_than(self, other: 'Aeroplane') -> bool:
        """
        Сравнивает высоту текущего самолета с другим.

        Args:
            other (Aeroplane): Другой объект самолета для сравнения.

        Returns:
            bool: True, если текущий самолет выше, иначе False.

        Raises:
            TypeError: Если other не является объектом Aeroplane.
        """
        if not isinstance(other, Aeroplane):
            raise TypeError("Can only compare with another Aeroplane")
        return self.altitude > other.altitude

    def is_faster_than(self, other: 'Aeroplane') -> bool:
        """
        Сравнивает скорость текущего самолета с другим.

        Args:
            other (Aeroplane): Другой объект самолета для сравнения.

        Returns:
            bool: True, если текущий самолет быстрее, иначе False.

        Raises:
            TypeError: Если other не является объектом Aeroplane.
        """
        if not isinstance(other, Aeroplane):
            raise TypeError("Can only compare with another Aeroplane")
        return self.speed > other.speed

    def __lt__(self, other: 'Aeroplane') -> bool:
        """
        Магический метод для сравнения самолетов по высоте (меньше <).

        Используется встроенной функцией sorted() для сортировки.

        Args:
            other (Aeroplane): Другой объект самолета.

        Returns:
            bool: True, если высота текущего самолета меньше высоты другого.
        """
        return self.altitude < other.altitude

    def __eq__(self, other: object) -> bool:
        """
        Магический метод для проверки равенства самолетов по-позывному.

        Args:
            other (object): Объект для сравнения.

        Returns:
            bool: True, если позывные совпадают.
        """
        if not isinstance(other, Aeroplane):
            return False
        return self.callsign == other.callsign

    def to_dict(self) -> Dict[str, Any]:
        """
        Преобразует объект самолета в словарь для сохранения в JSON.

        Returns:
            Dict[str, Any]: Словарь с данными самолета.
        """
        return {
            "callsign": self.callsign,
            "country": self.country,
            "speed": self.speed,
            "altitude": self.altitude
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Aeroplane':
        """
        Создает объект самолета из словаря.

        Args:
            data (Dict[str, Any]): Словарь с данными самолета.

        Returns:
            Aeroplane: Новый объект самолета.
        """
        return cls(
            callsign=data.get("callsign", "UNKNOWN"),
            country=data.get("country", "UNKNOWN"),
            speed=data.get("speed", 0.0),
            altitude=data.get("altitude", 0.0)
        )

    def __str__(self) -> str:
        """
        Возвращает человекочитаемое строковое представление самолета.

        Returns:
            str: Строка формата "Позывной | Страна: X | Скорость: Y м/с | Высота: Z м".
        """
        return f"{self.callsign} | Страна: {self.country} | Скорость: {self.speed} м/с | Высота: {self.altitude} м"

    def __repr__(self) -> str:
        """
        Возвращает техническое строковое представление объекта.

        Returns:
            str: Строка для отладки с именем класса и атрибутами.
        """
        return f"Aeroplane(callsign={self.callsign!r}, country={self.country!r}, speed={self.speed}, altitude={self.altitude})"

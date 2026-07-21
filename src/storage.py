"""
Модуль для работы с хранилищами данных о самолетах.
"""

import json
import os
from abc import ABC, abstractmethod
from typing import Any, Dict, List

from src.models import Aeroplane


class BaseStorage(ABC):
    """Абстрактный базовый класс для хранилищ данных о самолетах."""

    @abstractmethod
    def add(self, item: Aeroplane) -> None:
        pass

    @abstractmethod
    def get_all(self) -> List[Aeroplane]:
        pass

    @abstractmethod
    def delete(self, item: Aeroplane) -> bool:
        pass

    @abstractmethod
    def get_by_criteria(self, **kwargs: Any) -> List[Aeroplane]:
        pass


class JSONStorage(BaseStorage):
    """Реализация хранилища данных о самолетах в формате JSON."""

    def __init__(self, filepath: str = "data/aeroplanes.json") -> None:
        self.filepath: str = filepath
        # Создаем папку, если её нет
        directory = os.path.dirname(self.filepath)
        if directory and not os.path.exists(directory):
            os.makedirs(directory, exist_ok=True)
        # Создаем пустой файл, если его нет
        if not os.path.exists(self.filepath):
            self._save_to_file([])

    def _load_from_file(self) -> List[Dict[str, Any]]:
        try:
            with open(self.filepath, 'r', encoding='utf-8') as f:
                content = f.read()
                if not content.strip():
                    return []
                return json.loads(content)
        except (json.JSONDecodeError, FileNotFoundError):
            return []

    def _save_to_file(self, data: List[Dict[str, Any]]) -> None:
        with open(self.filepath, 'w', encoding='utf-8') as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
            f.flush()  # Принудительно сбрасываем буфер на диск
            os.fsync(f.fileno())  # Гарантируем запись на диск

    def add(self, item: Aeroplane) -> None:
        data: List[Dict[str, Any]] = self._load_from_file()
        if not any(d.get("callsign") == item.callsign for d in data):
            data.append(item.to_dict())
            self._save_to_file(data)

    def add_batch(self, items: List[Aeroplane]) -> int:
        """Пакетно добавляет список самолетов в хранилище."""
        data: List[Dict[str, Any]] = self._load_from_file()
        existing_callsigns = {d.get("callsign") for d in data}

        added_count = 0
        for item in items:
            if item.callsign not in existing_callsigns:
                data.append(item.to_dict())
                existing_callsigns.add(item.callsign)
                added_count += 1

        if added_count > 0:
            self._save_to_file(data)

        return added_count

    def get_all(self) -> List[Aeroplane]:
        data: List[Dict[str, Any]] = self._load_from_file()
        return [Aeroplane.from_dict(d) for d in data]

    def delete(self, item: Aeroplane) -> bool:
        data: List[Dict[str, Any]] = self._load_from_file()
        initial_len: int = len(data)
        data = [d for d in data if d.get("callsign") != item.callsign]

        if len(data) < initial_len:
            self._save_to_file(data)
            return True
        return False

    def get_by_criteria(self, **kwargs: Any) -> List[Aeroplane]:
        return self.get_all()

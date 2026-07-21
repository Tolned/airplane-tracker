"""
Модуль тестов для проекта отслеживания самолетов.

Покрывает все основные компоненты системы:
    - models.py: создание, валидация, сравнение, преобразование объектов Aeroplane.
    - storage.py: добавление, получение, удаление, пакетное добавление в JSONStorage.
    - api_client.py: работа с API через моки (без реальных запросов к интернету).

Для запуска тестов с отчетом о покрытии:
    python -m pytest tests/test_project.py --cov=src --cov-report=term-missing -v
"""

import json
import pytest
from unittest.mock import patch, MagicMock
from src.models import Aeroplane
from src.api_client import FlightAPI
from src.storage import JSONStorage


# =============================================================================
# ТЕСТЫ ДЛЯ models.py (Класс Aeroplane)
# =============================================================================

class TestAeroplaneCreation:
    """Тесты создания объекта Aeroplane."""

    def test_aeroplane_creation_valid_data(self) -> None:
        """Проверяет корректное создание объекта с валидными данными."""
        plane = Aeroplane("UAL123", "United States", 250.5, 10000.0)
        assert plane.callsign == "UAL123"
        assert plane.country == "United States"
        assert plane.speed == 250.5
        assert plane.altitude == 10000.0

    def test_aeroplane_creation_with_spaces(self) -> None:
        """Проверяет, что пробелы в начале/конце строк обрезаются."""
        plane = Aeroplane("  UAL123  ", "  USA  ", 100.0, 5000.0)
        assert plane.callsign == "UAL123"
        assert plane.country == "USA"


class TestAeroplaneValidation:
    """Тесты валидации входных данных."""

    def test_validation_empty_callsign(self) -> None:
        """Пустой callsign вызывает ValueError."""
        with pytest.raises(ValueError):
            Aeroplane("", "USA", 100, 1000)

    def test_validation_empty_country(self) -> None:
        """Пустая страна вызывает ValueError."""
        with pytest.raises(ValueError):
            Aeroplane("UAL123", "", 100, 1000)

    def test_validation_whitespace_callsign(self) -> None:
        """Callsign только из пробелов вызывает ValueError."""
        with pytest.raises(ValueError):
            Aeroplane("   ", "USA", 100, 1000)


class TestAeroplaneComparison:
    """Тесты сравнения самолетов."""

    def test_is_higher_than_true(self) -> None:
        """Проверяет is_higher_than, когда первый выше."""
        plane1 = Aeroplane("A1", "USA", 200.0, 5000.0)
        plane2 = Aeroplane("A2", "UK", 300.0, 10000.0)
        assert plane2.is_higher_than(plane1) is True

    def test_is_higher_than_false(self) -> None:
        """Проверяет is_higher_than, когда первый ниже."""
        plane1 = Aeroplane("A1", "USA", 200.0, 5000.0)
        plane2 = Aeroplane("A2", "UK", 300.0, 10000.0)
        assert plane1.is_higher_than(plane2) is False

    def test_is_faster_than_true(self) -> None:
        """Проверяет is_faster_than, когда первый быстрее."""
        plane1 = Aeroplane("A1", "USA", 200.0, 5000.0)
        plane2 = Aeroplane("A2", "UK", 300.0, 10000.0)
        assert plane2.is_faster_than(plane1) is True

    def test_is_faster_than_false(self) -> None:
        """Проверяет is_faster_than, когда первый медленнее."""
        plane1 = Aeroplane("A1", "USA", 200.0, 5000.0)
        plane2 = Aeroplane("A2", "UK", 300.0, 10000.0)
        assert plane1.is_faster_than(plane2) is False


    def test_sorting_by_altitude(self) -> None:
        """Проверяет сортировку самолетов по высоте через __lt__."""
        plane1 = Aeroplane("A1", "USA", 200.0, 5000.0)
        plane2 = Aeroplane("A2", "UK", 300.0, 10000.0)
        plane3 = Aeroplane("A3", "DE", 150.0, 7500.0)

        sorted_planes = sorted([plane1, plane2, plane3])
        assert sorted_planes[0].callsign == "A1"  # 5000
        assert sorted_planes[1].callsign == "A3"  # 7500
        assert sorted_planes[2].callsign == "A2"  # 10000

    def test_sorting_desc(self) -> None:
        """Проверяет сортировку по убыванию (DESC) — как требует ТЗ."""
        plane1 = Aeroplane("A1", "USA", 200.0, 5000.0)
        plane2 = Aeroplane("A2", "UK", 300.0, 10000.0)

        sorted_planes = sorted([plane1, plane2], reverse=True)
        assert sorted_planes[0].callsign == "A2"  # 10000 (выше)
        assert sorted_planes[1].callsign == "A1"  # 5000

    def test_equality_same_callsign(self) -> None:
        """Самолеты с одинаковым callsign считаются равными."""
        plane1 = Aeroplane("SAME", "USA", 200.0, 5000.0)
        plane2 = Aeroplane("SAME", "UK", 300.0, 10000.0)
        assert plane1 == plane2

    def test_equality_different_callsign(self) -> None:
        """Самолеты с разными callsign не равны."""
        plane1 = Aeroplane("DIFF1", "USA", 200.0, 5000.0)
        plane2 = Aeroplane("DIFF2", "USA", 200.0, 5000.0)
        assert plane1 != plane2


class TestAeroplaneSerialization:
    """Тесты преобразования в/из словаря."""

    def test_to_dict(self) -> None:
        """Проверяет преобразование объекта в словарь."""
        plane = Aeroplane("TEST", "Germany", 150.0, 3000.0)
        data = plane.to_dict()

        assert data["callsign"] == "TEST"
        assert data["country"] == "Germany"
        assert data["speed"] == 150.0
        assert data["altitude"] == 3000.0

    def test_from_dict(self) -> None:
        """Проверяет создание объекта из словаря."""
        data = {
            "callsign": "TEST",
            "country": "Germany",
            "speed": 150.0,
            "altitude": 3000.0
        }
        plane = Aeroplane.from_dict(data)

        assert plane.callsign == "TEST"
        assert plane.country == "Germany"
        assert plane.speed == 150.0
        assert plane.altitude == 3000.0

    def test_from_dict_missing_keys(self) -> None:
        """Создание из словаря с отсутствующими ключами использует дефолты."""
        data = {"callsign": "TEST"}
        plane = Aeroplane.from_dict(data)

        assert plane.callsign == "TEST"
        assert plane.country == "UNKNOWN"
        assert plane.speed == 0.0
        assert plane.altitude == 0.0

    def test_roundtrip_serialization(self) -> None:
        """Проверяет, что to_dict -> from_dict сохраняет данные."""
        original = Aeroplane("RT1", "Italy", 180.5, 6500.0)
        data = original.to_dict()
        restored = Aeroplane.from_dict(data)

        assert restored.callsign == original.callsign
        assert restored.country == original.country
        assert restored.speed == original.speed
        assert restored.altitude == original.altitude


class TestAeroplaneStringRepresentation:
    """Тесты строкового представления."""

    def test_str_contains_all_fields(self) -> None:
        """__str__ содержит все ключевые поля."""
        plane = Aeroplane("TEST", "Russia", 100.0, 5000.0)
        result = str(plane)

        assert "TEST" in result
        assert "Russia" in result
        assert "100.0" in result
        assert "5000.0" in result

    def test_repr_contains_class_name(self) -> None:
        """__repr__ содержит имя класса."""
        plane = Aeroplane("TEST", "Russia", 100.0, 5000.0)
        result = repr(plane)

        assert "Aeroplane" in result
        assert "TEST" in result


# =============================================================================
# ТЕСТЫ ДЛЯ storage.py (Класс JSONStorage)
# =============================================================================

class TestJSONStorageAdd:
    """Тесты добавления данных в хранилище."""

    def test_add_single_plane(self, temp_json_file: str, sample_plane: Aeroplane) -> None:
        """Добавление одного самолета."""
        storage = JSONStorage(filepath=temp_json_file)
        storage.add(sample_plane)

        planes = storage.get_all()
        assert len(planes) == 1
        assert planes[0].callsign == sample_plane.callsign

    def test_add_duplicate_not_added(self, temp_json_file: str, sample_plane: Aeroplane) -> None:
        """Дубликаты по callsign не добавляются."""
        storage = JSONStorage(filepath=temp_json_file)
        storage.add(sample_plane)
        storage.add(sample_plane)

        assert len(storage.get_all()) == 1

    def test_add_batch(self, temp_json_file: str, sample_planes_list: list) -> None:
        """Пакетное добавление списка самолетов."""
        storage = JSONStorage(filepath=temp_json_file)
        saved_count = storage.add_batch(sample_planes_list)

        assert saved_count == 4
        assert len(storage.get_all()) == 4

    def test_add_batch_with_duplicates(self, temp_json_file: str) -> None:
        """Пакетное добавление с дубликатами."""
        storage = JSONStorage(filepath=temp_json_file)
        plane1 = Aeroplane("DUP1", "USA", 100.0, 1000.0)
        plane2 = Aeroplane("DUP1", "USA", 200.0, 2000.0)  # Тот же callsign
        plane3 = Aeroplane("DUP2", "UK", 300.0, 3000.0)

        saved = storage.add_batch([plane1, plane2, plane3])
        assert saved == 2  # DUP1 добавится только один раз
        assert len(storage.get_all()) == 2


class TestJSONStorageGet:
    """Тесты получения данных из хранилища."""

    def test_get_all_empty(self, temp_json_file: str) -> None:
        """Получение из пустого файла."""
        storage = JSONStorage(filepath=temp_json_file)
        planes = storage.get_all()
        assert planes == []

    def test_get_all_with_data(self, temp_json_file: str, sample_plane: Aeroplane) -> None:
        """Получение всех данных после добавления."""
        storage = JSONStorage(filepath=temp_json_file)
        storage.add(sample_plane)

        planes = storage.get_all()
        assert len(planes) == 1
        assert planes[0].callsign == sample_plane.callsign

    def test_get_by_criteria_stub(self, temp_json_file: str, sample_plane: Aeroplane) -> None:
        """Заглушка get_by_criteria возвращает все данные."""
        storage = JSONStorage(filepath=temp_json_file)
        storage.add(sample_plane)

        result = storage.get_by_criteria(country="Germany")
        assert len(result) == 1


class TestJSONStorageDelete:
    """Тесты удаления данных из хранилища."""

    def test_delete_existing(self, temp_json_file: str, sample_plane: Aeroplane) -> None:
        """Удаление существующего самолета."""
        storage = JSONStorage(filepath=temp_json_file)
        storage.add(sample_plane)

        result = storage.delete(sample_plane)
        assert result is True
        assert len(storage.get_all()) == 0

    def test_delete_nonexistent(self, temp_json_file: str, sample_plane: Aeroplane) -> None:
        """Удаление несуществующего самолета возвращает False."""
        storage = JSONStorage(filepath=temp_json_file)
        result = storage.delete(sample_plane)
        assert result is False


class TestJSONStorageFileOperations:
    """Тесты работы с файлом."""


    def test_file_contains_valid_json(self, temp_json_file: str, sample_plane: Aeroplane) -> None:
        """Файл содержит валидный JSON."""
        storage = JSONStorage(filepath=temp_json_file)
        storage.add(sample_plane)

        with open(temp_json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        assert isinstance(data, list)
        assert len(data) == 1

    def test_handles_corrupted_json(self, temp_json_file: str) -> None:
        """Обработка поврежденного JSON-файла."""
        # Записываем невалидный JSON
        with open(temp_json_file, 'w', encoding='utf-8') as f:
            f.write("not a valid json {{{")

        storage = JSONStorage(filepath=temp_json_file)
        planes = storage.get_all()
        assert planes == []


# =============================================================================
# ТЕСТЫ ДЛЯ api_client.py (с моками)
# =============================================================================

class TestFlightAPIBbox:
    """Тесты получения координат страны."""

    @patch('src.api_client.requests.get')
    def test_get_country_bbox_success(self, mock_get: MagicMock) -> None:
        """Успешное получение bounding box."""
        mock_response = MagicMock()
        mock_response.json.return_value = [{
            "boundingbox": ["40.0", "50.0", "-10.0", "0.0"]
        }]
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        api = FlightAPI()
        bbox = api.get_country_bbox("Spain")

        assert bbox == [40.0, 50.0, -10.0, 0.0]
        mock_get.assert_called_once()

    @patch('src.api_client.requests.get')
    def test_get_country_bbox_empty_response(self, mock_get: MagicMock) -> None:
        """Пустой ответ от API."""
        mock_response = MagicMock()
        mock_response.json.return_value = []
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        api = FlightAPI()
        bbox = api.get_country_bbox("NonexistentCountry")

        assert bbox is None

    @patch('src.api_client.requests.get')
    def test_get_country_bbox_request_exception(self, mock_get: MagicMock) -> None:
        """Обработка исключения при запросе."""
        import requests
        mock_get.side_effect = requests.exceptions.RequestException("Network error")

        api = FlightAPI()
        bbox = api.get_country_bbox("Spain")

        assert bbox is None


class TestFlightAPIAeroplanes:
    """Тесты получения информации о самолетах."""

    @patch('src.api_client.requests.get')
    def test_get_aeroplanes_success(self, mock_get: MagicMock) -> None:
        """Успешное получение списка самолетов."""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "states": [
                ["icao1", "CALL123", "Germany", None, None, 250.0, None, 8000.0,
                 False, 250.0, None, None, None, None, None, None, None, None]
            ]
        }
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        api = FlightAPI()
        planes = api.get_aeroplanes_in_bbox([40.0, 50.0, -10.0, 0.0])

        assert len(planes) == 1
        assert planes[0]["callsign"] == "CALL123"
        assert planes[0]["country"] == "Germany"
        assert planes[0]["speed"] == 250.0
        assert planes[0]["altitude"] == 8000.0

    @patch('src.api_client.requests.get')
    def test_get_aeroplanes_empty_states(self, mock_get: MagicMock) -> None:
        """Пустой список самолетов."""
        mock_response = MagicMock()
        mock_response.json.return_value = {"states": []}
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        api = FlightAPI()
        planes = api.get_aeroplanes_in_bbox([40.0, 50.0, -10.0, 0.0])

        assert planes == []

    @patch('src.api_client.requests.get')
    def test_get_aeroplanes_with_none_values(self, mock_get: MagicMock) -> None:
        """Обработка None в данных OpenSky (скорость/высота)."""
        mock_response = MagicMock()
        mock_response.json.return_value = {
            "states": [
                ["icao1", "CALL123", "Germany", None, None, None, None, None,
                 False, None, None, None, None, None, None, None, None, None]
            ]
        }
        mock_response.raise_for_status = MagicMock()
        mock_get.return_value = mock_response

        api = FlightAPI()
        planes = api.get_aeroplanes_in_bbox([40.0, 50.0, -10.0, 0.0])

        assert len(planes) == 1
        assert planes[0]["speed"] == 0.0
        assert planes[0]["altitude"] == 0.0

    @patch('src.api_client.requests.get')
    def test_get_aeroplanes_request_exception(self, mock_get: MagicMock) -> None:
        """Обработка исключения при запросе к OpenSky."""
        import requests
        mock_get.side_effect = requests.exceptions.RequestException("Network error")

        api = FlightAPI()
        planes = api.get_aeroplanes_in_bbox([40.0, 50.0, -10.0, 0.0])

        assert planes == []

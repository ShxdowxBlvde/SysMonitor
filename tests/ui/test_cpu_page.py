
import os
from datetime import datetime

import pytest
from PySide6.QtWidgets import QApplication

from sysmonitor.core.models import (
    CPUInfo,
    CPUStaticInfo,
    RAMInfo,
    RAMStaticInfo,
    SystemSnapshot,
)
from sysmonitor.ui.pages.cpu_page import CPUPage


os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture(scope="session")
def qapp() -> QApplication:
    """Создаёт QApplication для GUI-тестов."""

    app = QApplication.instance()

    if app is None:
        app = QApplication([])

    app.setQuitOnLastWindowClosed(False)

    return app


@pytest.fixture
def cpu_page(qapp: QApplication) -> CPUPage:
    """Создаёт страницу CPU для каждого теста."""

    page = CPUPage()

    yield page

    page.close()
    page.deleteLater()


@pytest.fixture
def system_snapshot() -> SystemSnapshot:
    """Создаёт тестовый снимок системы."""

    return SystemSnapshot(
        timestamp=datetime.now(),
        cpu=CPUInfo(
            cpu_usage=45.5,
        ),
        cpu_static=CPUStaticInfo(
            name="AMD Ryzen 5 5600X",
            physical_cores=6,
            logical_cores=12,
            min_frequency=2200.0,
            max_frequency=3700.0,
            l3_cache=32 * 1024 * 1024,
        ),
        ram=RAMInfo(
            ram_used=8000,
            ram_total=16000,
        ),
        ram_static=RAMStaticInfo(
            modules=[],
        ),
        disks=[],
        gpu=None,
    )


def test_cpu_page_creation(cpu_page: CPUPage) -> None:
    """Проверяет создание основных элементов страницы."""

    assert cpu_page._usage_value.text() == "—"

    assert cpu_page._physical_cores_value.text() == "—"
    assert cpu_page._logical_cores_value.text() == "—"

    assert cpu_page._min_frequency_value.text() == "—"
    assert cpu_page._max_frequency_value.text() == "—"

    assert cpu_page._model_value.text() == "—"
    assert cpu_page._l3_cache_value.text() == "—"


def test_update_snapshot(
    cpu_page: CPUPage,
    system_snapshot: SystemSnapshot,
) -> None:
    """Проверяет обновление всех характеристик CPU."""

    cpu_page.update_snapshot(system_snapshot)

    assert cpu_page._usage_value.text() == "45.5%"

    assert cpu_page._processor_name.text() == "AMD Ryzen 5 5600X"
    assert cpu_page._model_value.text() == "AMD Ryzen 5 5600X"

    assert cpu_page._physical_cores_value.text() == "6"
    assert cpu_page._logical_cores_value.text() == "12"

    assert cpu_page._min_frequency_value.text() == "2.20 GHz"
    assert cpu_page._max_frequency_value.text() == "3.70 GHz"

    assert cpu_page._l3_cache_value.text() == "32 MB"


def test_update_snapshot_with_missing_data(
    cpu_page: CPUPage,
) -> None:
    """Проверяет обработку отсутствующих характеристик CPU."""

    snapshot = SystemSnapshot(
        timestamp=datetime.now(),
        cpu=CPUInfo(
            cpu_usage=10.0,
        ),
        cpu_static=CPUStaticInfo(
            name="Unknown processor",
            physical_cores=None,
            logical_cores=None,
            min_frequency=None,
            max_frequency=None,
            l3_cache=None,
        ),
        ram=RAMInfo(
            ram_used=8000,
            ram_total=16000,
        ),
        ram_static=RAMStaticInfo(
            modules=[],
        ),
        disks=[],
        gpu=None,
    )

    cpu_page.update_snapshot(snapshot)

    assert cpu_page._usage_value.text() == "10.0%"

    assert cpu_page._physical_cores_value.text() == "Not reported"
    assert cpu_page._logical_cores_value.text() == "Not reported"

    assert cpu_page._min_frequency_value.text() == "Not reported"
    assert cpu_page._max_frequency_value.text() == "Not reported"

    assert cpu_page._l3_cache_value.text() == "Not reported"


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (2200.0, "2.20 GHz"),
        (3700.0, "3.70 GHz"),
        (4000.0, "4.00 GHz"),
        (None, "Not reported"),
        (0.0, "Not reported"),
        (-100.0, "Not reported"),
    ],
)
def test_format_frequency(
    value: float | None,
    expected: str,
) -> None:
    """Проверяет преобразование частоты процессора."""

    assert CPUPage._format_frequency(value) == expected


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (32 * 1024 * 1024, "32 MB"),
        (16 * 1024 * 1024, "16 MB"),
        (64 * 1024 * 1024, "64 MB"),
        (None, "Not reported"),
        (0, "Not reported"),
        (-1024, "Not reported"),
    ],
)
def test_format_cache(
    value: int | None,
    expected: str,
) -> None:
    """Проверяет преобразование размера L3 Cache."""

    assert CPUPage._format_cache(value) == expected


def test_graph_receives_cpu_usage(
    cpu_page: CPUPage,
    system_snapshot: SystemSnapshot,
) -> None:
    """Проверяет передачу загрузки CPU в график."""

    cpu_page.update_snapshot(system_snapshot)

    assert cpu_page._cpu_graph._values == [45.5]


def test_graph_accumulates_history(
    cpu_page: CPUPage,
    system_snapshot: SystemSnapshot,
) -> None:
    """Проверяет накопление истории загрузки CPU."""

    cpu_page.update_snapshot(system_snapshot)
    cpu_page.update_snapshot(system_snapshot)

    assert cpu_page._cpu_graph._values == [45.5, 45.5]


def test_scroll_area_has_dark_theme(
    cpu_page: CPUPage,
) -> None:
    """Проверяет оформление области прокрутки."""

    stylesheet = cpu_page._scroll_area.styleSheet()

    assert COLORS_BACKGROUND in stylesheet
    assert "QScrollBar:vertical" in stylesheet
    assert "QScrollBar::handle:vertical" in stylesheet
    assert cpu_page._scroll_area.horizontalScrollBarPolicy().name == (
        "ScrollBarAlwaysOff"
    )


COLORS_BACKGROUND = "#0B0E12"

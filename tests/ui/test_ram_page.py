import os
from datetime import datetime
from PySide6.QtCore import Qt
import pytest

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

from PySide6.QtWidgets import QApplication, QLabel

from sysmonitor.core.models import (
    CPUInfo,
    CPUStaticInfo,
    DiskInfo,
    RAMInfo,
    RAMModuleInfo,
    RAMStaticInfo,
    SystemSnapshot,
)
from sysmonitor.ui.pages.ram_page import RAMPage
from sysmonitor.ui.styles import COLORS


@pytest.fixture(scope="session")
def app() -> QApplication:
    """Создаёт QApplication для UI-тестов."""

    application = QApplication.instance()

    if application is None:
        application = QApplication([])

    return application


@pytest.fixture
def ram_page(app: QApplication) -> RAMPage:
    """Создаёт страницу RAM для тестирования."""

    page = RAMPage()
    yield page

    page.close()
    page.deleteLater()
    app.processEvents()


@pytest.fixture
def ram_modules() -> list[RAMModuleInfo]:
    """Возвращает тестовые характеристики модулей RAM."""

    return [
        RAMModuleInfo(
            capacity=8 * 1024**3,
            speed=3200,
            configured_speed=3200,
            manufacturer="Kingston",
            part_number="KF432C16",
        ),
        RAMModuleInfo(
            capacity=8 * 1024**3,
            speed=3200,
            configured_speed=3200,
            manufacturer="Kingston",
            part_number="KF432C16",
        ),
    ]


@pytest.fixture
def snapshot(
    ram_modules: list[RAMModuleInfo],
) -> SystemSnapshot:
    """Возвращает тестовый снимок состояния системы."""

    return SystemSnapshot(
        timestamp=datetime.now(),
        cpu=CPUInfo(cpu_usage=25.0),
        cpu_static=CPUStaticInfo(
            name="Test CPU",
            physical_cores=6,
            logical_cores=12,
            min_frequency=800.0,
            max_frequency=4400.0,
            l3_cache=32 * 1024**2,
        ),
        ram=RAMInfo(
            ram_used=8 * 1024**3,
            ram_total=16 * 1024**3,
        ),
        ram_static=RAMStaticInfo(
            modules=ram_modules,
        ),
        disks=[],
        gpu=None,
    )


def test_page_creation(ram_page: RAMPage) -> None:
    """Проверяет создание страницы."""

    assert ram_page.objectName() == "RAMPage"
    assert ram_page._scroll_area is not None
    assert ram_page._ram_graph is not None


def test_update_snapshot(
    ram_page: RAMPage,
    snapshot: SystemSnapshot,
) -> None:
    """Проверяет обновление основных показателей RAM."""

    ram_page.update_snapshot(snapshot)

    assert ram_page._usage_value.text() == "50.0%"
    assert ram_page._usage_details.text() == "8.0 GB used of 16.0 GB"

    assert ram_page._total_capacity_value.text() == "16.0 GB"
    assert ram_page._modules_count_value.text() == "2"
    assert ram_page._frequency_value.text() == "3200 MHz"


def test_update_snapshot_with_empty_modules(
    ram_page: RAMPage,
) -> None:
    """Проверяет обработку отсутствующих характеристик модулей."""

    snapshot = SystemSnapshot(
        timestamp=datetime.now(),
        cpu=CPUInfo(cpu_usage=10.0),
        cpu_static=CPUStaticInfo(
            name="Test CPU",
            physical_cores=6,
            logical_cores=12,
            min_frequency=800.0,
            max_frequency=4400.0,
            l3_cache=32 * 1024**2,
        ),
        ram=RAMInfo(
            ram_used=4 * 1024**3,
            ram_total=16 * 1024**3,
        ),
        ram_static=RAMStaticInfo(modules=[]),
        disks=[],
        gpu=None,
    )

    ram_page.update_snapshot(snapshot)

    assert ram_page._total_capacity_value.text() == "Not reported"
    assert ram_page._modules_count_value.text() == "0"
    assert ram_page._frequency_value.text() == "Not reported"


def test_calculate_usage() -> None:
    """Проверяет вычисление процента использования памяти."""

    assert RAMPage._calculate_usage(8, 16) == 50.0
    assert RAMPage._calculate_usage(0, 16) == 0.0
    assert RAMPage._calculate_usage(16, 16) == 100.0
    assert RAMPage._calculate_usage(20, 16) == 100.0
    assert RAMPage._calculate_usage(8, 0) == 0.0


@pytest.mark.parametrize(
    ("value", "expected"),
    [
        (8 * 1024**3, "8.0 GB"),
        (16 * 1024**3, "16.0 GB"),
        (None, "Not reported"),
        (0, "Not reported"),
        (-1, "Not reported"),
    ],
)
def test_format_capacity(
    value: int | None,
    expected: str,
) -> None:
    """Проверяет форматирование объёма памяти."""

    assert RAMPage._format_capacity(value) == expected


@pytest.mark.parametrize(
    ("speed", "configured_speed", "expected"),
    [
        (3200, 3200, "3200 MHz"),
        (3200, 3000, "3000 MHz"),
        (3200, None, "3200 MHz"),
        (None, 3200, "3200 MHz"),
        (None, None, "Not reported"),
        (0, 0, "Not reported"),
    ],
)
def test_get_module_frequency(
    speed: int | None,
    configured_speed: int | None,
    expected: str,
) -> None:
    """Проверяет выбор частоты отдельного модуля."""

    module = RAMModuleInfo(
        capacity=8 * 1024**3,
        speed=speed,
        configured_speed=configured_speed,
        manufacturer=None,
        part_number=None,
    )

    assert RAMPage._get_module_frequency(module) == expected


def test_get_memory_frequency(
    ram_modules: list[RAMModuleInfo],
) -> None:
    """Проверяет определение общей частоты модулей."""

    assert RAMPage._get_memory_frequency(ram_modules) == "3200 MHz"


def test_get_memory_frequency_with_different_speeds() -> None:
    """Проверяет обработку модулей с разными частотами."""

    modules = [
        RAMModuleInfo(
            capacity=8 * 1024**3,
            speed=3200,
            configured_speed=3200,
            manufacturer=None,
            part_number=None,
        ),
        RAMModuleInfo(
            capacity=8 * 1024**3,
            speed=2666,
            configured_speed=2666,
            manufacturer=None,
            part_number=None,
        ),
    ]

    assert RAMPage._get_memory_frequency(modules) == "Mixed"


def test_get_memory_frequency_without_reported_speed() -> None:
    """Проверяет отсутствие данных о частоте."""

    modules = [
        RAMModuleInfo(
            capacity=8 * 1024**3,
            speed=None,
            configured_speed=None,
            manufacturer=None,
            part_number=None,
        ),
    ]

    assert RAMPage._get_memory_frequency(modules) == "Not reported"


def test_graph_receives_usage(
    ram_page: RAMPage,
    snapshot: SystemSnapshot,
) -> None:
    """Проверяет передачу процента использования в график."""

    ram_page.update_snapshot(snapshot)

    assert ram_page._ram_graph._values == [50.0]


def test_graph_accumulates_history(
    ram_page: RAMPage,
    snapshot: SystemSnapshot,
) -> None:
    """Проверяет накопление истории использования RAM."""

    ram_page.update_snapshot(snapshot)
    ram_page.update_snapshot(snapshot)
    ram_page.update_snapshot(snapshot)

    assert len(ram_page._ram_graph._values) == 3
    assert ram_page._ram_graph._values == [50.0, 50.0, 50.0]


def test_modules_are_displayed(
    ram_page: RAMPage,
    snapshot: SystemSnapshot,
) -> None:
    """Проверяет отображение всех установленных модулей."""

    ram_page.update_snapshot(snapshot)

    assert ram_page._modules_layout.count() == 2


def test_modules_are_replaced_on_update(
    ram_page: RAMPage,
    snapshot: SystemSnapshot,
) -> None:
    """Проверяет, что повторное обновление не дублирует модули."""

    ram_page.update_snapshot(snapshot)
    ram_page.update_snapshot(snapshot)

    assert ram_page._modules_layout.count() == 2


def test_scroll_area_uses_dark_theme(
    ram_page: RAMPage,
) -> None:
    """Проверяет оформление области прокрутки."""

    assert (
        ram_page._scroll_area.verticalScrollBarPolicy()
        == Qt.ScrollBarPolicy.ScrollBarAsNeeded
    )

    assert (
        ram_page._scroll_area.horizontalScrollBarPolicy()
        == Qt.ScrollBarPolicy.ScrollBarAlwaysOff
    )

    assert COLORS["background"] in ram_page._scroll_area.styleSheet()

import os
from types import SimpleNamespace

import pytest
from PySide6.QtWidgets import QApplication, QLabel, QProgressBar

from sysmonitor.core.models import DiskInfo
from sysmonitor.ui.pages.disk_page import DiskPage


@pytest.fixture(scope="session")
def qapp():
    """Создаёт QApplication для UI-тестов"""

    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

    app = QApplication.instance()

    if app is None:
        app = QApplication([])

    yield app


@pytest.fixture
def disk_page(qapp):
    """Создаёт страницу накопителей"""

    page = DiskPage()
    yield page
    page.close()
    page.deleteLater()


def create_disk(
    device: str = "C:",
    mountpoint: str = "C:\\",
    total: int = 512 * 1024,
    used: int = 200 * 1024,
    free: int = 312 * 1024,
    percent: float = 39.1,
) -> DiskInfo:
    """Создаёт тестовый накопитель"""

    return DiskInfo(
        device=device,
        mountpoint=mountpoint,
        total=total,
        used=used,
        free=free,
        percent=percent,
    )


def create_snapshot(disks: list[DiskInfo]):
    """Создаёт тестовый системный снимок."""

    return SimpleNamespace(disks=disks)


def get_usage_label(card) -> QLabel:
    """Находит подпись с процентом заполнения диска"""

    labels = card.findChildren(QLabel)

    for label in labels:
        if label.objectName() == "DiskUsageLabel":
            return label

    raise AssertionError("Disk usage label was not found")


def test_disk_page_creation(disk_page):
    """Проверяет начальное состояние страницы."""

    assert not disk_page._empty_label.isHidden()
    assert len(disk_page._disk_cards) == 0


def test_update_snapshot_displays_disk_information(disk_page):
    """Проверяет отображение всех данных накопителя"""

    disk = create_disk()

    disk_page.update_snapshot(create_snapshot([disk]))

    key = disk_page._get_disk_key(disk)
    card_data = disk_page._disk_cards[key]

    (
        card,
        name_label,
        mountpoint_label,
        capacity_label,
        used_label,
        free_label,
        progress_bar,
    ) = card_data

    usage_label = get_usage_label(card)

    assert name_label.text() == "C:"
    assert mountpoint_label.text() == "Mount point: C:\\"

    assert capacity_label.text() == "512.0 GB"
    assert used_label.text() == "Used: 200.0 GB"
    assert free_label.text() == "Free: 312.0 GB"

    assert usage_label.text() == "Usage: 39.1%"
    assert progress_bar.value() == 39

    assert not disk_page._empty_label.isVisible()


def test_disk_page_converts_mb_to_gb(disk_page):
    """Проверяет преобразование MB в GB."""

    disk = create_disk(
        total=16 * 1024,
        used=6 * 1024,
        free=10 * 1024,
        percent=37.5,
    )

    disk_page.update_snapshot(create_snapshot([disk]))

    key = disk_page._get_disk_key(disk)

    (
        _,
        _,
        _,
        capacity_label,
        used_label,
        free_label,
        _,
    ) = disk_page._disk_cards[key]

    assert capacity_label.text() == "16.0 GB"
    assert used_label.text() == "Used: 6.0 GB"
    assert free_label.text() == "Free: 10.0 GB"


def test_update_snapshot_updates_existing_card(disk_page):
    """Проверяет обновление карточки без её пересоздания"""

    disk = create_disk()

    disk_page.update_snapshot(create_snapshot([disk]))

    key = disk_page._get_disk_key(disk)
    original_card = disk_page._disk_cards[key][0]

    updated_disk = create_disk(
        total=512 * 1024,
        used=300 * 1024,
        free=212 * 1024,
        percent=58.6,
    )

    disk_page.update_snapshot(create_snapshot([updated_disk]))

    (
        card,
        _,
        _,
        capacity_label,
        used_label,
        free_label,
        progress_bar,
    ) = disk_page._disk_cards[key]

    usage_label = get_usage_label(card)

    assert card is original_card

    assert capacity_label.text() == "512.0 GB"
    assert used_label.text() == "Used: 300.0 GB"
    assert free_label.text() == "Free: 212.0 GB"

    assert usage_label.text() == "Usage: 58.6%"
    assert progress_bar.value() == 59


def test_update_snapshot_removes_missing_disk(disk_page):
    """Проверяет удаление исчезнувшего накопителя"""

    disk_c = create_disk(
        device="C:",
        mountpoint="C:\\",
    )

    disk_d = create_disk(
        device="D:",
        mountpoint="D:\\",
    )

    disk_page.update_snapshot(
        create_snapshot([disk_c, disk_d])
    )

    assert len(disk_page._disk_cards) == 2

    key_c = disk_page._get_disk_key(disk_c)
    key_d = disk_page._get_disk_key(disk_d)

    disk_page.update_snapshot(
        create_snapshot([disk_c])
    )

    assert key_c in disk_page._disk_cards
    assert key_d not in disk_page._disk_cards

    assert len(disk_page._disk_cards) == 1


def test_update_snapshot_displays_empty_state(disk_page):
    """Проверяет пустое состояние при отсутствии накопителей"""

    disk = create_disk()

    disk_page.update_snapshot(create_snapshot([disk]))

    assert disk_page._empty_label.isHidden()

    disk_page.update_snapshot(create_snapshot([]))

    assert not disk_page._empty_label.isHidden()
    assert len(disk_page._disk_cards) == 0


def test_disk_page_handles_zero_total_capacity(disk_page):
    """Проверяет обработку накопителя с неизвестным объёмом"""

    disk = create_disk(
        total=0,
        used=0,
        free=0,
        percent=0.0,
    )

    disk_page.update_snapshot(create_snapshot([disk]))

    key = disk_page._get_disk_key(disk)

    (
        card,
        _,
        _,
        capacity_label,
        used_label,
        free_label,
        progress_bar,
    ) = disk_page._disk_cards[key]

    usage_label = get_usage_label(card)

    assert capacity_label.text() == "Not reported"
    assert used_label.text() == "Used: Not reported"
    assert free_label.text() == "Free: Not reported"

    assert usage_label.text() == "Usage: Not reported"
    assert progress_bar.value() == 0
    assert progress_bar.isHidden()

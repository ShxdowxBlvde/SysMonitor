
import os
from types import SimpleNamespace

import pytest
from PySide6.QtWidgets import QApplication, QLabel

from sysmonitor.core.models import GPUInfo
from sysmonitor.ui.pages.gpu_page import GPUPage


os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")


@pytest.fixture(scope="session")
def qapp() -> QApplication:
    """Создаёт QApplication для тестирования PySide6."""
    app = QApplication.instance()

    if app is None:
        app = QApplication([])

    return app


@pytest.fixture
def gpu_page(qapp: QApplication) -> GPUPage:
    """Создаёт страницу GPU для отдельного теста."""
    page = GPUPage()
    yield page
    page.close()
    page.deleteLater()


def create_snapshot(
    gpu: GPUInfo | None,
) -> SimpleNamespace:
    """Создаёт объект снимка системы с заданными данными GPU."""
    return SimpleNamespace(gpu=gpu)


def get_page_texts(page: GPUPage) -> list[str]:
    """Возвращает текст всех QLabel на странице."""
    return [
        label.text()
        for label in page.findChildren(QLabel)
    ]


def test_gpu_page_initialization(gpu_page: GPUPage) -> None:
    """Страница GPU создаётся с необходимыми графиками."""
    assert gpu_page._gpu_graph is not None
    assert gpu_page._vram_graph is not None

    assert gpu_page._gpu_graph._values == []
    assert gpu_page._vram_graph._values == []


def test_update_snapshot_with_gpu_data(gpu_page: GPUPage) -> None:
    """Страница отображает полученные данные видеокарты."""
    gpu = GPUInfo(
        name="NVIDIA GeForce RTX 5060",
        gpu_usage=35.0,
        vram_used=2048,
        vram_total=8192,
    )

    gpu_page.update_snapshot(create_snapshot(gpu))

    texts = get_page_texts(gpu_page)

    assert "NVIDIA GeForce RTX 5060" in texts
    assert any("35.0%" in text for text in texts)
    assert any("2.0 GB" in text for text in texts)
    assert any("8.0 GB" in text for text in texts)
    assert any("6.0 GB" in text for text in texts)


def test_gpu_usage_graph_updates(gpu_page: GPUPage) -> None:
    """График загрузки GPU получает новые значения."""
    first_gpu = GPUInfo(
        name="NVIDIA GeForce RTX 5060",
        gpu_usage=25.0,
        vram_used=1024,
        vram_total=8192,
    )

    second_gpu = GPUInfo(
        name="NVIDIA GeForce RTX 5060",
        gpu_usage=45.0,
        vram_used=2048,
        vram_total=8192,
    )

    gpu_page.update_snapshot(create_snapshot(first_gpu))
    gpu_page.update_snapshot(create_snapshot(second_gpu))

    assert gpu_page._gpu_graph._values == [25.0, 45.0]


def test_vram_usage_graph_updates(gpu_page: GPUPage) -> None:
    """График VRAM отображает процент занятой видеопамяти."""
    gpu = GPUInfo(
        name="NVIDIA GeForce RTX 5060",
        gpu_usage=10.0,
        vram_used=4096,
        vram_total=8192,
    )

    gpu_page.update_snapshot(create_snapshot(gpu))

    assert gpu_page._vram_graph._values == [50.0]


def test_update_snapshot_without_gpu(gpu_page: GPUPage) -> None:
    """При отсутствии GPU страница сбрасывает показатели."""
    gpu = GPUInfo(
        name="NVIDIA GeForce RTX 5060",
        gpu_usage=50.0,
        vram_used=4096,
        vram_total=8192,
    )

    gpu_page.update_snapshot(create_snapshot(gpu))
    gpu_page.update_snapshot(create_snapshot(None))

    texts = get_page_texts(gpu_page)

    assert gpu_page._gpu_graph._values == []
    assert gpu_page._vram_graph._values == []

    assert any("Not available" in text for text in texts)


def test_update_snapshot_with_zero_vram_total(
    gpu_page: GPUPage,
) -> None:
    """При неизвестном объёме VRAM график видеопамяти очищается."""
    gpu = GPUInfo(
        name="NVIDIA GeForce RTX 5060",
        gpu_usage=20.0,
        vram_used=1024,
        vram_total=0,
    )

    gpu_page.update_snapshot(create_snapshot(gpu))

    texts = get_page_texts(gpu_page)

    assert gpu_page._gpu_graph._values == [20.0]
    assert gpu_page._vram_graph._values == []

    assert any("Not reported" in text for text in texts)


def test_gpu_usage_is_clamped_to_valid_range(
    gpu_page: GPUPage,
) -> None:
    """Загрузка GPU ограничивается диапазоном от 0 до 100."""
    gpu = GPUInfo(
        name="NVIDIA GeForce RTX 5060",
        gpu_usage=150.0,
        vram_used=1024,
        vram_total=8192,
    )

    gpu_page.update_snapshot(create_snapshot(gpu))

    assert gpu_page._gpu_graph._values == [100.0]

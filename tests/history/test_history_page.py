from __future__ import annotations

from collections.abc import Callable, Generator
from datetime import datetime

import pytest
from PySide6.QtWidgets import QApplication

from sysmonitor.ui.pages.history_page import HistoryPage


@pytest.fixture
def make_history_page(
    qapp: QApplication,
) -> Generator[Callable[[], HistoryPage], None, None]:
    """Создаёт HistoryPage и гарантированно закрывает виджет и график после теста"""

    created_pages: list[HistoryPage] = []

    def _factory() -> HistoryPage:
        page = HistoryPage()
        created_pages.append(page)
        return page

    yield _factory

    for page in created_pages:
        page.close()
        page.deleteLater()

    qapp.processEvents()


def test_history_page_initializes_controls(
    qapp: QApplication,
    make_history_page: Callable[[], HistoryPage],
) -> None:
    """Проверяет инициализацию фильтров периода, метрик и графика"""

    page = make_history_page()
    page.show()
    qapp.processEvents()

    assert page._period_combo.count() == 4
    assert page._metric_combo.count() == 3
    assert page._status_label.text() == "Loading history..."
    assert page._plot_widget is not None


def test_history_page_emits_history_requested_on_period_change(
    qapp: QApplication,
    make_history_page: Callable[[], HistoryPage],
) -> None:
    """Проверяет отправку сигнала history_requested при смене периода"""

    page = make_history_page()

    requests: list[tuple[datetime, datetime]] = []
    page.history_requested.connect(lambda start, end: requests.append((start, end)))

    page._period_combo.setCurrentIndex(1)
    qapp.processEvents()

    assert len(requests) == 1
    start, end = requests[0]
    assert end > start

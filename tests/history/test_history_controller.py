from __future__ import annotations

from collections.abc import Generator
from datetime import datetime
from unittest.mock import Mock

import pytest
from PySide6.QtWidgets import QApplication

from sysmonitor.ui.controllers.history_controller import HistoryController
from tests.history.conftest import SignalCollector


@pytest.fixture
def service() -> Mock:
    mock = Mock()
    mock.get_history.return_value = []
    mock.delete_all.return_value = 3
    return mock


@pytest.fixture
def controller(
    qapp: QApplication,
    service: Mock,
) -> Generator[HistoryController, None, None]:
    ctrl = HistoryController(service)
    yield ctrl

    if ctrl._thread is not None:
        stopped = SignalCollector(ctrl.history_stopped)
        ctrl.shutdown(2000)
        stopped.close()

    qapp.processEvents()


def test_controller_loads_history_and_clears_it(
    qapp: QApplication,
    controller: HistoryController,
    service: Mock,
) -> None:
    loaded = SignalCollector(controller.history_loaded)
    cleared = SignalCollector(controller.history_cleared)
    stopped = SignalCollector(controller.history_stopped)

    controller.start()

    assert controller._thread is not None
    assert controller._thread.isRunning()

    start = datetime(2026, 12, 1)
    end = datetime(2026, 12, 2)
    controller.load_history(start, end)

    assert loaded.wait(2000)
    assert len(loaded.received) == 1
    service.get_history.assert_called_once_with(start=start, end=end)

    controller.clear_history()

    assert cleared.wait(2000)
    assert len(cleared.received) == 1
    assert cleared.received[0][0] == 3
    service.delete_all.assert_called_once_with()

    controller.stop()

    assert stopped.wait(2000)
    qapp.processEvents()

    assert controller._thread is None
    assert controller._worker is None


def test_controller_does_not_dispatch_requests_before_start(
    qapp: QApplication,
    controller: HistoryController,
    service: Mock,
) -> None:
    controller.load_history(datetime(2026, 12, 1), datetime(2026, 12, 2))
    controller.clear_history()

    service.get_history.assert_not_called()
    service.delete_all.assert_not_called()


def test_stop_without_started_thread_emits_stopped_signal(
    qapp: QApplication,
    controller: HistoryController,
) -> None:
    stopped = SignalCollector(controller.history_stopped)

    try:
        controller.stop()
        assert len(stopped.received) == 1
    finally:
        stopped.close()

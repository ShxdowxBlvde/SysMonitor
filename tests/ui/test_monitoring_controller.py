from collections.abc import Generator
from typing import Any
from unittest.mock import Mock

import pytest
from PySide6.QtCore import QCoreApplication, QEvent, QEventLoop, QTimer, SignalInstance

from sysmonitor.services.monitoring_service import MonitoringService
from sysmonitor.ui.controllers.monitoring_controller import (
    MonitoringController,
)


class SignalCollector:
    """Надёжно собирает и ожидает любые сигналы PySide6 между потоками."""

    def __init__(self, signal: SignalInstance) -> None:
        self.received: list[tuple[Any, ...]] = []
        self._loop = QEventLoop()
        signal.connect(self._on_signal)

    def _on_signal(self, *args: Any) -> None:
        self.received.append(args)
        if self._loop.isRunning():
            self._loop.quit()

    def wait(self, timeout: int = 2000) -> bool:
        if self.received:
            return True

        timer = QTimer()
        timer.setSingleShot(True)
        timer.timeout.connect(self._loop.quit)
        timer.start(timeout)

        self._loop.exec()
        timer.stop()

        return len(self.received) > 0


@pytest.fixture
def monitoring_service() -> Mock:
    """Создаёт mock сервиса мониторинга."""

    service = Mock(spec=MonitoringService)
    service.collect.return_value = object()

    return service


@pytest.fixture
def controller(
    qt_app: QCoreApplication,
) -> Generator[MonitoringController, None, None]:
    """Создаёт контроллер и гарантирует корректную остановку потока после теста."""

    ctrl = MonitoringController(interval=60_000)

    yield ctrl

    thread = ctrl._thread
    if thread is not None:
        stopped = SignalCollector(ctrl.monitoring_stopped)
        ctrl.stop()
        stopped.wait(2000)
        thread.wait(2000)

    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    qt_app.processEvents()


def test_start_creates_thread_and_receives_snapshot(
    qt_app: QCoreApplication,
    controller: MonitoringController,
    monitoring_service: Mock,
) -> None:
    """Проверяет запуск рабочего потока и получение данных."""

    snapshot_collector = SignalCollector(controller.snapshot_received)
    stopped_collector = SignalCollector(controller.monitoring_stopped)

    controller.start(monitoring_service)
    thread = controller._thread
    assert thread is not None

    assert snapshot_collector.wait()

    monitoring_service.start.assert_called_once()
    monitoring_service.collect.assert_called_once()

    controller.stop()

    assert stopped_collector.wait()
    assert thread.wait(2000)

    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    qt_app.processEvents()

    monitoring_service.stop.assert_called_once()
    assert controller._thread is None
    assert controller._worker is None


def test_stop_without_start_emits_monitoring_stopped(
    controller: MonitoringController,
) -> None:
    """Проверяет остановку контроллера без запущенного потока."""

    stopped_collector = SignalCollector(controller.monitoring_stopped)

    controller.stop()

    assert len(stopped_collector.received) == 1
    assert controller._thread is None


def test_start_error_is_forwarded_and_thread_stops(
    qt_app: QCoreApplication,
    controller: MonitoringController,
    monitoring_service: Mock,
) -> None:
    """Проверяет обработку ошибки запуска в рабочем потоке."""

    monitoring_service.start.side_effect = RuntimeError(
        "Service startup failed"
    )

    error_collector = SignalCollector(controller.error_occurred)
    stopped_collector = SignalCollector(controller.monitoring_stopped)

    controller.start(monitoring_service)
    thread = controller._thread
    assert thread is not None

    assert error_collector.wait()
    assert stopped_collector.wait()
    assert thread.wait(2000)

    QCoreApplication.sendPostedEvents(None, QEvent.Type.DeferredDelete)
    qt_app.processEvents()

    assert "Service startup failed" in error_collector.received[0][0]

    monitoring_service.start.assert_called_once()
    monitoring_service.stop.assert_called_once()

    assert controller._thread is None
    assert controller._worker is None

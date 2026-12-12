from collections.abc import Generator
from typing import Any
from unittest.mock import Mock

import pytest
from PySide6.QtCore import (
    QCoreApplication,
    QEventLoop,
    QTimer,
    SignalInstance,
)

from sysmonitor.services.monitoring_service import MonitoringService
from sysmonitor.ui.controllers.monitoring_controller import (
    MonitoringController,
)


class SignalCollector:
    """Собирает и ожидает сигналы PySide6 между потоками."""

    def __init__(self, signal: SignalInstance) -> None:
        self.received: list[tuple[Any, ...]] = []
        self._signal = signal
        self._loop = QEventLoop()
        self._connected = True
        self._signal.connect(self._on_signal)

    def _on_signal(self, *args: Any) -> None:
        self.received.append(args)

        if self._loop.isRunning():
            self._loop.quit()

    def wait(self, timeout: int = 2000) -> bool:
        try:
            if self.received:
                return True

            QTimer.singleShot(timeout, self._loop.quit)
            self._loop.exec()

            return bool(self.received)
        finally:
            self.close()

    def close(self) -> None:
        if not self._connected:
            return
        self._connected = False
        try:
            self._signal.disconnect(self._on_signal)
        except (RuntimeError, TypeError):
            pass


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
    """Создаёт контроллер и гарантирует остановку мониторинга."""

    ctrl = MonitoringController(interval=60_000)

    yield ctrl

    if ctrl._thread is not None:
        stopped_collector = SignalCollector(ctrl.monitoring_stopped)
        ctrl.shutdown(2000)
        stopped_collector.close()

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

    assert controller._thread is not None

    assert snapshot_collector.wait()

    monitoring_service.start.assert_called_once()
    monitoring_service.collect.assert_called_once()

    controller.stop()

    assert stopped_collector.wait()
    qt_app.processEvents()

    monitoring_service.stop.assert_called_once()

    assert controller._thread is None
    assert controller._worker is None


def test_stop_without_start_emits_monitoring_stopped(
    controller: MonitoringController,
) -> None:
    """Проверяет остановку контроллера без запущенного потока."""

    stopped_collector = SignalCollector(controller.monitoring_stopped)

    try:
        controller.stop()
        assert len(stopped_collector.received) == 1
        assert controller._thread is None
    finally:
        stopped_collector.close()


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

    assert controller._thread is not None

    assert error_collector.wait()
    assert stopped_collector.wait()

    assert "Service startup failed" in error_collector.received[0][0]

    qt_app.processEvents()

    monitoring_service.start.assert_called_once()
    monitoring_service.stop.assert_called_once()

    assert controller._thread is None
    assert controller._worker is None

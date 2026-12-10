
from unittest.mock import Mock

import pytest
from PySide6.QtTest import QSignalSpy
from PySide6.QtCore import QCoreApplication

from sysmonitor.services.monitoring_service import MonitoringService
from sysmonitor.ui.workers.monitoring_worker import MonitoringWorker


@pytest.fixture
def monitoring_service() -> Mock:
    """Создаёт mock сервиса мониторинга."""

    service = Mock(spec=MonitoringService)
    service.collect.return_value = object()

    return service


def test_start_starts_service_and_collects_snapshot(
    qt_app: QCoreApplication,
    monitoring_service: Mock,
) -> None:
    """Проверяет запуск сервиса и получение первого снимка."""

    worker = MonitoringWorker(
        monitoring_service=monitoring_service,
        interval=60_000,
    )

    snapshot_spy = QSignalSpy(worker.snapshot_ready)

    worker.start()

    monitoring_service.start.assert_called_once()
    monitoring_service.collect.assert_called_once()

    assert snapshot_spy.count() == 1

    worker.stop()


def test_stop_stops_service_and_emits_finished(
    qt_app: QCoreApplication,
    monitoring_service: Mock,
) -> None:
    """Проверяет корректную остановку Worker."""

    worker = MonitoringWorker(
        monitoring_service=monitoring_service,
    )

    finished_spy = QSignalSpy(worker.finished)

    worker.start()
    worker.stop()

    monitoring_service.stop.assert_called_once()
    assert finished_spy.count() == 1


def test_stop_is_idempotent(
    qt_app: QCoreApplication,
    monitoring_service: Mock,
) -> None:
    """Повторная остановка не должна завершать сервис повторно."""

    worker = MonitoringWorker(
        monitoring_service=monitoring_service,
    )

    finished_spy = QSignalSpy(worker.finished)

    worker.start()
    worker.stop()
    worker.stop()

    monitoring_service.stop.assert_called_once()
    assert finished_spy.count() == 1


def test_start_error_emits_error_and_finishes(
    qt_app: QCoreApplication,
    monitoring_service: Mock,
) -> None:
    """Проверяет обработку ошибки при запуске сервиса."""

    monitoring_service.start.side_effect = RuntimeError(
        "Service startup failed"
    )

    worker = MonitoringWorker(
        monitoring_service=monitoring_service,
    )

    error_spy = QSignalSpy(worker.error_occurred)
    finished_spy = QSignalSpy(worker.finished)

    worker.start()

    assert error_spy.count() == 1
    assert finished_spy.count() == 1

    assert "Service startup failed" in error_spy.at(0)[0]

    monitoring_service.stop.assert_called_once()


def test_collect_error_stops_worker(
    qt_app: QCoreApplication,
    monitoring_service: Mock,
) -> None:
    """Проверяет остановку Worker при ошибке сбора данных."""

    monitoring_service.collect.side_effect = RuntimeError(
        "Collection failed"
    )

    worker = MonitoringWorker(
        monitoring_service=monitoring_service,
    )

    error_spy = QSignalSpy(worker.error_occurred)
    finished_spy = QSignalSpy(worker.finished)

    worker.start()

    assert error_spy.count() == 1
    assert finished_spy.count() == 1

    assert "Collection failed" in error_spy.at(0)[0]

    monitoring_service.stop.assert_called_once()

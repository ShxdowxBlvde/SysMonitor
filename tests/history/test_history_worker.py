from __future__ import annotations

from collections.abc import Generator
from datetime import UTC, datetime
from unittest.mock import Mock

import pytest
from PySide6.QtCore import QObject, Qt, QThread, Signal
from PySide6.QtWidgets import QApplication

from sysmonitor.core.models import SystemSnapshot
from sysmonitor.services.history_service import (
    HistoryService,
    HistoryStatistics,
    MetricStatistics,
)
from sysmonitor.ui.workers.history_worker import HistoryWorker
from tests.history.conftest import SignalCollector


class _WorkerTrigger(QObject):
    """Вспомогательный отправитель сигналов для вызова слотов в потоке воркера"""

    save_requested = Signal(object)
    load_requested = Signal(object, object)
    clear_requested = Signal()
    stop_requested = Signal()


@pytest.fixture
def worker_thread(qapp: QApplication) -> Generator[QThread, None, None]:
    """Создаёт QThread и гарантирует его полное завершение после теста"""

    thread = QThread()
    yield thread

    if thread.isRunning():
        thread.quit()
        qapp.processEvents()
        assert thread.wait(2000), "Поток HistoryWorker не завершился вовремя"

    thread.deleteLater()
    qapp.processEvents()


def test_history_worker_loads_history_and_calculates_statistics(
    qapp: QApplication,
    worker_thread: QThread,
) -> None:
    """Проверяет загрузку истории и расчёт статистики в рабочем потоке"""

    record_1 = Mock(
        timestamp=datetime(2026, 3, 21, 10, 0, tzinfo=UTC),
        cpu_usage=20.0,
        ram_used=4.0,
        ram_total=16.0,
        gpu_usage=50.0,
        vram_used=2.0,
        vram_total=8.0,
    )
    record_2 = Mock(
        timestamp=datetime(2026, 3, 21, 10, 1, tzinfo=UTC),
        cpu_usage=40.0,
        ram_used=8.0,
        ram_total=16.0,
        gpu_usage=None,
        vram_used=None,
        vram_total=None,
    )

    service = Mock(spec=HistoryService)
    service.get_history.return_value = [record_1, record_2]

    worker = HistoryWorker(history_service=service)
    worker.moveToThread(worker_thread)

    trigger = _WorkerTrigger()
    trigger.load_requested.connect(worker.load_history)
    trigger.stop_requested.connect(worker.stop)
    worker.finished.connect(worker_thread.quit, Qt.ConnectionType.DirectConnection)

    loaded_collector = SignalCollector(worker.history_loaded)
    finished_collector = SignalCollector(worker.finished)

    worker_thread.start()

    start = datetime(2026, 3, 21, 9, 0, tzinfo=UTC)
    end = datetime(2026, 3, 21, 11, 0, tzinfo=UTC)
    trigger.load_requested.emit(start, end)

    assert loaded_collector.wait()

    data, stats = loaded_collector.received[0]
    assert len(data) == 2
    assert data[0]["cpu_usage"] == 20.0
    assert isinstance(stats, HistoryStatistics)
    assert stats.cpu_usage == MetricStatistics(average=30.0, minimum=20.0, maximum=40.0)
    assert stats.ram_usage == MetricStatistics(average=37.5, minimum=25.0, maximum=50.0)
    assert stats.gpu_usage == MetricStatistics(average=50.0, minimum=50.0, maximum=50.0)

    trigger.stop_requested.emit()
    assert finished_collector.wait()

    assert worker_thread.wait(2000)
    worker.deleteLater()
    qapp.processEvents()


def test_history_worker_clears_history_and_emits_count(
    qapp: QApplication,
    worker_thread: QThread,
) -> None:
    """Проверяет очистку истории и отправку количества удалённых записей"""

    service = Mock(spec=HistoryService)
    service.delete_all.return_value = 15

    worker = HistoryWorker(history_service=service)
    worker.moveToThread(worker_thread)

    trigger = _WorkerTrigger()
    trigger.clear_requested.connect(worker.clear_history)
    trigger.stop_requested.connect(worker.stop)
    worker.finished.connect(worker_thread.quit, Qt.ConnectionType.DirectConnection)

    cleared_collector = SignalCollector(worker.history_cleared)
    finished_collector = SignalCollector(worker.finished)

    worker_thread.start()
    trigger.clear_requested.emit()

    assert cleared_collector.wait()
    assert cleared_collector.received[0][0] == 15
    service.delete_all.assert_called_once()

    trigger.stop_requested.emit()
    assert finished_collector.wait()

    assert worker_thread.wait(2000)
    worker.deleteLater()
    qapp.processEvents()


def test_history_worker_emits_error_when_service_fails(
    qapp: QApplication,
    worker_thread: QThread,
) -> None:
    """Проверяет обработку исключения при ошибке сервиса истории"""

    service = Mock(spec=HistoryService)
    service.get_history.side_effect = RuntimeError("Database error")

    worker = HistoryWorker(history_service=service)
    worker.moveToThread(worker_thread)

    trigger = _WorkerTrigger()
    trigger.load_requested.connect(worker.load_history)
    trigger.stop_requested.connect(worker.stop)
    worker.finished.connect(worker_thread.quit, Qt.ConnectionType.DirectConnection)

    error_collector = SignalCollector(worker.error_occurred)
    finished_collector = SignalCollector(worker.finished)

    worker_thread.start()

    start = datetime(2026, 3, 21, 9, 0, tzinfo=UTC)
    end = datetime(2026, 3, 21, 11, 0, tzinfo=UTC)
    trigger.load_requested.emit(start, end)

    assert error_collector.wait()
    assert "Failed to load history: Database error" in error_collector.received[0][0]

    trigger.stop_requested.emit()
    assert finished_collector.wait()

    assert worker_thread.wait(2000)
    worker.deleteLater()
    qapp.processEvents()


def test_history_worker_respects_save_interval(
    qapp: QApplication,
    worker_thread: QThread,
) -> None:
    """Проверяет троттлинг сохранения снимков по интервалу"""

    service = Mock(spec=HistoryService)
    snapshot = Mock(spec=SystemSnapshot)

    worker = HistoryWorker(history_service=service, save_interval=60_000)
    worker.moveToThread(worker_thread)

    trigger = _WorkerTrigger()
    trigger.save_requested.connect(worker.save_snapshot)
    trigger.stop_requested.connect(worker.stop)
    worker.finished.connect(worker_thread.quit, Qt.ConnectionType.DirectConnection)

    finished_collector = SignalCollector(worker.finished)

    worker_thread.start()

    trigger.save_requested.emit(snapshot)
    trigger.save_requested.emit(snapshot)
    trigger.stop_requested.emit()

    assert finished_collector.wait()
    assert worker_thread.wait(2000)

    service.save_snapshot.assert_called_once_with(snapshot)

    worker.deleteLater()
    qapp.processEvents()

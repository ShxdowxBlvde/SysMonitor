from PySide6.QtCore import QObject, Qt, QThread, Signal

from sysmonitor.services.monitoring_service import MonitoringService
from sysmonitor.ui.workers.monitoring_worker import MonitoringWorker


class MonitoringController(QObject):
    """Управляет рабочим потоком мониторинга."""

    snapshot_received = Signal(object)
    error_occurred = Signal(str)
    monitoring_stopped = Signal()

    stop_requested = Signal()

    def __init__(
        self,
        interval: int = 1000,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)

        self._interval = interval
        self._thread: QThread | None = None
        self._worker: MonitoringWorker | None = None

    def start(self, monitoring_service: MonitoringService) -> None:
        """Создаёт поток и запускает мониторинг."""

        if self._thread is not None:
            return

        self._thread = QThread()
        self._worker = MonitoringWorker(
            monitoring_service=monitoring_service,
            interval=self._interval,
        )

        self._worker.moveToThread(self._thread)

        self._thread.started.connect(self._worker.start)

        self._worker.snapshot_ready.connect(self.snapshot_received)
        self._worker.error_occurred.connect(self.error_occurred)

        self._worker.finished.connect(self._thread.quit)
        self._worker.finished.connect(self._worker.deleteLater)

        self._thread.finished.connect(self._thread.deleteLater)
        self._thread.finished.connect(self._on_thread_finished)

        self.stop_requested.connect(
            self._worker.stop,
            Qt.ConnectionType.QueuedConnection,
        )

        self._thread.start()

    def stop(self) -> None:
        """Асинхронно останавливает мониторинг."""

        thread = self._thread

        if thread is None:
            self.monitoring_stopped.emit()
            return

        if thread.isRunning():
            self.stop_requested.emit()
        else:
            self._on_thread_finished()

    def shutdown(self, timeout: int = 3000) -> None:
        """Ждёт полного завершения фонового потока при закрытии приложения."""

        thread = self._thread
        if thread is None:
            return

        self.stop()
        if thread.isRunning():
            thread.wait(timeout)


    def _on_thread_finished(self) -> None:
        """Освобождает ссылки после завершения потока."""

        # Qt автоматически отключает все сигналы при deleteLater(),
        # поэтому вызывать disconnect() у удалённого C++ объекта нельзя.
        self._thread = None
        self._worker = None

        self.monitoring_stopped.emit()

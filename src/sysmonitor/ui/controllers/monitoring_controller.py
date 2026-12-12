from PySide6.QtCore import QObject, Qt, QThread, Signal

from sysmonitor.services.monitoring_service import MonitoringService
from sysmonitor.ui.workers.monitoring_worker import MonitoringWorker


class MonitoringController(QObject):
    """Управляет рабочим потоком мониторинга"""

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
        """Создаёт поток и запускает мониторинг"""

        if self._thread is not None:
            return

        thread = QThread()
        worker = MonitoringWorker(
            monitoring_service=monitoring_service,
            interval=self._interval,
        )

        worker.moveToThread(thread)

        thread.started.connect(worker.start)

        worker.snapshot_ready.connect(self.snapshot_received)
        worker.error_occurred.connect(self.error_occurred)

        worker.finished.connect(thread.quit)
        thread.finished.connect(self._on_thread_finished)

        self.stop_requested.connect(
            worker.stop,
            Qt.ConnectionType.QueuedConnection,
        )

        self._thread = thread
        self._worker = worker

        thread.start()

    def stop(self) -> None:
        """Асинхронно останавливает мониторинг"""

        thread = self._thread

        if thread is None:
            self.monitoring_stopped.emit()
            return

        if thread.isRunning():
            self.stop_requested.emit()
        else:
            self._on_thread_finished()

    def shutdown(self, timeout: int = 3000) -> None:
        """Ждёт полного завершения фонового потока при закрытии приложения"""

        thread = self._thread
        if thread is None:
            return

        self.stop()
        if thread.isRunning():
            thread.wait(timeout)

        # На случай, если сигнал finished ещё не успел обработаться в event loop
        if self._thread is not None:
            self._on_thread_finished()

    def _on_thread_finished(self) -> None:
        """Гарантирует завершение потока ОС и безопасно освобождает ресурсы"""

        thread = self._thread
        worker = self._worker

        if thread is None and worker is None:
            return

        self._thread = None
        self._worker = None

        if worker is not None:
            try:
                self.stop_requested.disconnect(worker.stop)
            except (RuntimeError, TypeError):
                pass
            worker.deleteLater()

        if thread is not None:
            # Блокируемся на микросекунды, пока нативный поток ОС полностью
            # не выйдет из C++ функций завершения до вызова deleteLater()
            thread.wait()
            thread.deleteLater()

        self.monitoring_stopped.emit()

from datetime import datetime

from PySide6.QtCore import QObject, Qt, QThread, Signal, Slot

from sysmonitor.core.models import SystemSnapshot
from sysmonitor.services.history_service import HistoryService
from sysmonitor.ui.workers.history_worker import HistoryWorker


class HistoryController(QObject):
    """Управляет потоком истории системы"""

    error_occurred = Signal(str)
    history_stopped = Signal()

    snapshot_requested = Signal(object)
    history_requested = Signal(object, object)
    clear_requested = Signal()
    stop_requested = Signal()

    history_loaded = Signal(object, object)
    history_cleared = Signal(int)

    def __init__(
        self,
        history_service: HistoryService,
        save_interval: int = 5000,
        parent: QObject | None = None,
    ) -> None:
        super().__init__(parent)

        self._history_service = history_service
        self._save_interval = save_interval

        self._thread: QThread | None = None
        self._worker: HistoryWorker | None = None

    def start(self) -> None:
        """Создаёт поток и запускает worker"""

        if self._thread is not None:
            return

        thread = QThread()
        worker = HistoryWorker(
            history_service=self._history_service,
            save_interval=self._save_interval,
        )

        worker.moveToThread(thread)

        self.snapshot_requested.connect(
            worker.save_snapshot,
            Qt.ConnectionType.QueuedConnection,
        )

        self.history_requested.connect(
            worker.load_history,
            Qt.ConnectionType.QueuedConnection,
        )

        self.clear_requested.connect(
            worker.clear_history,
            Qt.ConnectionType.QueuedConnection,
        )

        self.stop_requested.connect(
            worker.stop,
            Qt.ConnectionType.QueuedConnection,
        )

        worker.error_occurred.connect(self.error_occurred)
        worker.history_loaded.connect(self.history_loaded)
        worker.history_cleared.connect(self.history_cleared)

        worker.finished.connect(thread.quit, Qt.ConnectionType.DirectConnection)
        thread.finished.connect(self._on_thread_finished)

        self._thread = thread
        self._worker = worker

        thread.start()

    @Slot(object)
    def save_snapshot(self, snapshot: SystemSnapshot) -> None:
        """Передаёт снимок в поток истории"""

        if self._thread is None or not self._thread.isRunning():
            return

        self.snapshot_requested.emit(snapshot)

    @Slot(object, object)
    def load_history(
        self,
        start: datetime,
        end: datetime,
    ) -> None:
        """Запрашивает загрузку истории"""

        if self._thread is None or not self._thread.isRunning():
            return

        self.history_requested.emit(start, end)

    @Slot()
    def clear_history(self) -> None:
        """Запрашивает очистку истории"""

        if self._thread is None or not self._thread.isRunning():
            return

        self.clear_requested.emit()

    def stop(self) -> None:
        """Асинхронно останавливает поток истории"""

        thread = self._thread

        if thread is None:
            self.history_stopped.emit()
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

        if self._thread is not None:
            self._on_thread_finished()

    def _on_thread_finished(self) -> None:
        """Освобождает ресурсы после завершения потока"""

        thread = self._thread
        worker = self._worker

        if thread is None and worker is None:
            return

        self._thread = None
        self._worker = None

        if worker is not None:
            for signal, slot in (
                (self.snapshot_requested, worker.save_snapshot),
                (self.history_requested, worker.load_history),
                (self.clear_requested, worker.clear_history),
                (self.stop_requested, worker.stop),
            ):
                try:
                    signal.disconnect(slot)
                except (RuntimeError, TypeError):
                    pass

            worker.deleteLater()

        if thread is not None:
            thread.wait()
            thread.deleteLater()

        self.history_stopped.emit()

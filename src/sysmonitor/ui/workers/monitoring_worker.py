
from PySide6.QtCore import QObject, QTimer, Signal, Slot

from sysmonitor.core.models import SystemSnapshot
from sysmonitor.services.monitoring_service import MonitoringService


class MonitoringWorker(QObject):
    """Выполняет сбор системных показателей в отдельном потоке."""

    snapshot_ready = Signal(object)
    error_occurred = Signal(str)
    finished = Signal()

    def __init__(
        self,
        monitoring_service: MonitoringService,
        interval: int = 1000,
    ) -> None:
        super().__init__()

        self._monitoring_service = monitoring_service
        self._interval = interval

        self._timer = QTimer(self)
        self._timer.timeout.connect(self._collect)

        self._service_started = False
        self._is_finished = False

    @Slot()
    def start(self) -> None:
        """Запускает мониторинг."""

        try:
            self._service_started = True
            self._monitoring_service.start()

            self._timer.start(self._interval)
            self._collect()

        except Exception as error:  # noqa: BLE001
            self.error_occurred.emit(str(error))
            self._shutdown()

    @Slot()
    def _collect(self) -> None:
        """Собирает данные и отправляет снимок системы."""

        if self._is_finished:
            return

        try:
            snapshot: SystemSnapshot = self._monitoring_service.collect()
            self.snapshot_ready.emit(snapshot)

        except Exception as error:  # noqa: BLE001
            self.error_occurred.emit(str(error))
            self._shutdown()

    @Slot()
    def stop(self) -> None:
        """Останавливает мониторинг."""

        self._shutdown()

    def _shutdown(self) -> None:
        """Завершает работу worker."""

        if self._is_finished:
            print("[WORKER] Already finished")
            return

        print("[WORKER] Shutdown started")

        self._is_finished = True
        self._timer.stop()

        if self._service_started:
            try:
                print("[WORKER] Stopping monitoring service")
                self._monitoring_service.stop()
                print("[WORKER] Monitoring service stopped")

            except Exception as error:  # noqa: BLE001
                print(f"[WORKER] Stop error: {error}")
                self.error_occurred.emit(str(error))

        print("[WORKER] Emitting finished")
        self.finished.emit()

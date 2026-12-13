
import time
from datetime import datetime

from statistics import fmean

from sysmonitor.services.history_service import (
    HistoryService,
    HistoryStatistics,
    MetricStatistics,
)
from PySide6.QtCore import QObject, Signal, Slot

from sysmonitor.core.models import SystemSnapshot
from sysmonitor.services.history_service import HistoryService


class HistoryWorker(QObject):
    """Выполняет операции с историей в отдельном потоке"""

    error_occurred = Signal(str)
    finished = Signal()

    history_loaded = Signal(object, object)
    history_cleared = Signal(int)

    def __init__(
        self,
        history_service: HistoryService,
        save_interval: int = 5000,
    ) -> None:
        super().__init__()

        self._history_service = history_service
        self._save_interval = save_interval / 1000

        self._last_saved_at: float | None = None
        self._is_finished = False

    @Slot(object)
    def save_snapshot(self, snapshot: SystemSnapshot) -> None:
        """Сохраняет снимок с заданным интервалом"""

        if self._is_finished:
            return

        current_time = time.monotonic()

        if self._last_saved_at is not None:
            elapsed = current_time - self._last_saved_at

            if elapsed < self._save_interval:
                return

        try:
            self._history_service.save_snapshot(snapshot)
            self._last_saved_at = current_time

        except Exception as error:  # noqa: BLE001
            self.error_occurred.emit(
                f"Failed to save history: {error}"
            )

    @Slot(object, object)
    def load_history(
        self,
        start: datetime,
        end: datetime,
    ) -> None:
        """Загружает историю и рассчитывает статистику за период."""

        if self._is_finished:
            return

        try:
            records = self._history_service.get_history(
                start=start,
                end=end,
            )

            data = [
                {
                    "timestamp": record.timestamp.timestamp(),
                    "cpu_usage": record.cpu_usage,
                    "ram_used": record.ram_used,
                    "ram_total": record.ram_total,
                    "gpu_usage": record.gpu_usage,
                    "vram_used": record.vram_used,
                    "vram_total": record.vram_total,
                }
                for record in records
            ]

            cpu_values = [
                record.cpu_usage
                for record in records
            ]

            ram_values = [
                record.ram_used / record.ram_total * 100
                for record in records
                if record.ram_total > 0
            ]

            gpu_values = [
                record.gpu_usage
                for record in records
                if record.gpu_usage is not None
            ]

            statistics = HistoryStatistics(
                cpu_usage=self._calculate_statistics(cpu_values),
                ram_usage=self._calculate_statistics(ram_values),
                gpu_usage=self._calculate_statistics(gpu_values),
            )

            self.history_loaded.emit(data, statistics)

        except Exception as error:  # noqa: BLE001
            self.error_occurred.emit(
                f"Failed to load history: {error}"
            )
            
    @staticmethod
    def _calculate_statistics(
        values: list[float],
    ) -> MetricStatistics | None:
        if not values:
            return None

        return MetricStatistics(
            average=fmean(values),
            minimum=min(values),
            maximum=max(values),
        )

    @Slot()
    def clear_history(self) -> None:
        """Удаляет все записи истории"""

        if self._is_finished:
            return

        try:
            deleted_count = self._history_service.delete_all()
            self.history_cleared.emit(deleted_count)

        except Exception as error:  # noqa: BLE001
            self.error_occurred.emit(
                f"Failed to clear history: {error}"
            )

    @Slot()
    def stop(self) -> None:
        """Завершает работу worker"""

        if self._is_finished:
            return

        self._is_finished = True
        self.finished.emit()

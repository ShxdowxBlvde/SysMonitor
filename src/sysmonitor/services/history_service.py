
from dataclasses import dataclass
from datetime import datetime
from statistics import fmean

from repositories.history_repository import HistoryRepository
from sysmonitor.core.models import SystemSnapshot
from sysmonitor.database.models import SystemSnapshotRecord


@dataclass(frozen=True)
class MetricStatistics:
    """Статистика одного показателя"""

    average: float
    minimum: float
    maximum: float


@dataclass(frozen=True)
class HistoryStatistics:
    """Статистика показателей системы"""

    cpu_usage: MetricStatistics | None
    ram_usage: MetricStatistics | None
    gpu_usage: MetricStatistics | None


class HistoryService:
    """Управляет историей и статистикой системы"""

    def __init__(self, repository: HistoryRepository) -> None:
        self._repository = repository

    def save_snapshot(self, snapshot: SystemSnapshot) -> None:
        self._repository.save(snapshot)

    def get_history(
        self,
        start: datetime | None = None,
        end: datetime | None = None,
        limit: int | None = None,
    ) -> list[SystemSnapshotRecord]:
        return self._repository.get_history(
            start=start,
            end=end,
            limit=limit,
        )

    def delete_before(self, timestamp: datetime) -> int:
        return self._repository.delete_before(timestamp)

    def delete_all(self) -> int:
        """Удаляет всю историю измерений"""

        return self._repository.delete_all()

    def get_statistics(
        self,
        start: datetime | None = None,
        end: datetime | None = None,
    ) -> HistoryStatistics:
        records = self._repository.get_history(
            start=start,
            end=end,
        )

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

        return HistoryStatistics(
            cpu_usage=self._calculate_statistics(cpu_values),
            ram_usage=self._calculate_statistics(ram_values),
            gpu_usage=self._calculate_statistics(gpu_values),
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


from datetime import datetime

from sqlalchemy import delete, select
from sqlalchemy.orm import Session, sessionmaker

from sysmonitor.core.models import SystemSnapshot
from sysmonitor.database.models import SystemSnapshotRecord


class HistoryRepository:
    """Отвечает за сохранение и получение истории измерений"""

    def __init__(
        self,
        session_factory: sessionmaker[Session],
    ) -> None:
        self._session_factory = session_factory

    def save(self, snapshot: SystemSnapshot) -> None:
        """Сохраняет снимок системы"""

        gpu = snapshot.gpu

        disks = [
            {
                "device": disk.device,
                "mountpoint": disk.mountpoint,
                "total": disk.total,
                "used": disk.used,
                "free": disk.free,
                "percent": disk.percent,
            }
            for disk in snapshot.disks
        ]

        record = SystemSnapshotRecord(
            timestamp=snapshot.timestamp,
            cpu_usage=snapshot.cpu.cpu_usage,
            ram_used=snapshot.ram.ram_used,
            ram_total=snapshot.ram.ram_total,
            gpu_name=gpu.name if gpu else None,
            gpu_usage=gpu.gpu_usage if gpu else None,
            vram_used=gpu.vram_used if gpu else None,
            vram_total=gpu.vram_total if gpu else None,
            disks=disks,
        )

        with self._session_factory() as session:
            try:
                session.add(record)
                session.commit()
            except Exception:
                session.rollback()
                raise

    def get_history(
        self,
        start: datetime | None = None,
        end: datetime | None = None,
        limit: int | None = None,
    ) -> list[SystemSnapshotRecord]:
        """Возвращает историю за указанный период"""

        statement = select(SystemSnapshotRecord)

        if start is not None:
            statement = statement.where(
                SystemSnapshotRecord.timestamp >= start
            )

        if end is not None:
            statement = statement.where(
                SystemSnapshotRecord.timestamp <= end
            )

        statement = statement.order_by(
            SystemSnapshotRecord.timestamp.desc()
        )

        if limit is not None:
            if limit <= 0:
                return []

            statement = statement.limit(limit)

        with self._session_factory() as session:
            records = list(session.scalars(statement).all())

        records.reverse()

        return records

    def delete_before(self, timestamp: datetime) -> int:
        """Удаляет записи старше указанной даты"""

        statement = delete(SystemSnapshotRecord).where(
            SystemSnapshotRecord.timestamp < timestamp
        )

        with self._session_factory() as session:
            try:
                result = session.execute(statement)
                session.commit()
                return int(result.rowcount or 0)
            except Exception:
                session.rollback()
                raise

    
    def delete_all(self) -> int:
        """Удаляет всю историю измерений"""

        statement = delete(SystemSnapshotRecord)

        with self._session_factory() as session:
            try:
                result = session.execute(statement)
                session.commit()
                return int(result.rowcount or 0)
            except Exception:
                session.rollback()
                raise


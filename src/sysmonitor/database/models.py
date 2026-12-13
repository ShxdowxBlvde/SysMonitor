
from datetime import datetime

from sqlalchemy import DateTime, Float, Integer, JSON, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column


class Base(DeclarativeBase):
    """Базовый класс ORM-моделей."""


class SystemSnapshotRecord(Base):
    """Историческая запись показателей системы."""

    __tablename__ = "system_snapshots"

    id: Mapped[int] = mapped_column(
        Integer,
        primary_key=True,
        autoincrement=True,
    )

    timestamp: Mapped[datetime] = mapped_column(
        DateTime,
        nullable=False,
        index=True,
    )

    # CPU
    cpu_usage: Mapped[float] = mapped_column(
        Float,
        nullable=False,
    )

    # RAM
    ram_used: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    ram_total: Mapped[int] = mapped_column(
        Integer,
        nullable=False,
    )

    # GPU
    gpu_name: Mapped[str | None] = mapped_column(
        String(255),
        nullable=True,
    )

    gpu_usage: Mapped[float | None] = mapped_column(
        Float,
        nullable=True,
    )

    vram_used: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    vram_total: Mapped[int | None] = mapped_column(
        Integer,
        nullable=True,
    )

    # Диски
    disks: Mapped[list[dict[str, str | int | float]]] = mapped_column(
        JSON,
        nullable=False,
        default=list,
    )

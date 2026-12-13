import os
from collections.abc import Callable
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import QEventLoop, QTimer, SignalInstance
from PySide6.QtWidgets import QApplication
from sqlalchemy.engine import URL

from repositories.history_repository import HistoryRepository
from sysmonitor.core.models import (
    CPUInfo,
    CPUStaticInfo,
    DiskInfo,
    GPUInfo,
    RAMInfo,
    RAMModuleInfo,
    RAMStaticInfo,
    SystemSnapshot,
)
from sysmonitor.database.database import create_database
from sysmonitor.services.history_service import HistoryService


class SignalCollector:
    """Собирает и ожидает сигналы PySide6 между потоками"""

    def __init__(self, signal: SignalInstance) -> None:
        self.received: list[tuple[Any, ...]] = []
        self._signal = signal
        self._loop = QEventLoop()
        self._connected = True
        self._signal.connect(self._on_signal)

    def _on_signal(self, *args: Any) -> None:
        self.received.append(args)

        if self._loop.isRunning():
            self._loop.quit()

    def wait(self, timeout: int = 2000) -> bool:
        try:
            if self.received:
                return True

            QTimer.singleShot(timeout, self._loop.quit)
            self._loop.exec()

            return bool(self.received)
        finally:
            self.close()

    def close(self) -> None:
        if not self._connected:
            return
        self._connected = False
        try:
            self._signal.disconnect(self._on_signal)
        except (RuntimeError, TypeError):
            pass


@pytest.fixture(scope="session")
def qapp():
    """Один QApplication на весь набор Qt-тестов"""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    yield app
    app.processEvents()


@pytest.fixture
def database(tmp_path: Path):
    """Изолированная SQLite-база для каждого теста"""
    db_path = tmp_path / "history_test.db"
    db = create_database(URL.create("sqlite+pysqlite", database=str(db_path)))
    db.initialize()
    yield db
    db.close()


@pytest.fixture
def repository(database):
    return HistoryRepository(database.session_factory)


@pytest.fixture
def history_service(repository):
    return HistoryService(repository)


@pytest.fixture
def snapshot_factory() -> Callable[..., SystemSnapshot]:
    """Фабрика полноценных SystemSnapshot для тестов."""
    def make_snapshot(
        *,
        timestamp: datetime | None = None,
        cpu_usage: float = 25.0,
        ram_used: int = 4_000,
        ram_total: int = 16_000,
        gpu: GPUInfo | None = None,
        disks: list[DiskInfo] | None = None,
    ) -> SystemSnapshot:
        return SystemSnapshot(
            timestamp=timestamp or datetime.now(),
            cpu=CPUInfo(cpu_usage=cpu_usage),
            cpu_static=CPUStaticInfo(
                name="Test CPU",
                physical_cores=6,
                logical_cores=12,
                min_frequency=800.0,
                max_frequency=4400.0,
                l3_cache=32,
            ),
            ram=RAMInfo(ram_used=ram_used, ram_total=ram_total),
            ram_static=RAMStaticInfo(
                modules=[
                    RAMModuleInfo(
                        capacity=16_000,
                        speed=3200,
                        configured_speed=3200,
                        manufacturer="Test",
                        part_number="TEST-16",
                    )
                ]
            ),
            disks=disks or [],
            gpu=gpu,
        )
    return make_snapshot


@pytest.fixture
def three_snapshots(snapshot_factory):
    base_time = datetime(2026, 12, 1, 12, 0, 0)
    return [
        snapshot_factory(
            timestamp=base_time,
            cpu_usage=20.0,
            ram_used=4_000,
            ram_total=16_000,
            gpu=GPUInfo("Test GPU", 10.0, 1_000, 8_000),
        ),
        snapshot_factory(
            timestamp=base_time + timedelta(minutes=1),
            cpu_usage=40.0,
            ram_used=8_000,
            ram_total=16_000,
            gpu=GPUInfo("Test GPU", 30.0, 2_000, 8_000),
        ),
        snapshot_factory(
            timestamp=base_time + timedelta(minutes=2),
            cpu_usage=60.0,
            ram_used=12_000,
            ram_total=16_000,
            gpu=None,
        ),
    ]


from datetime import datetime, timedelta

import pytest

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
from repositories.history_repository import HistoryRepository
from sysmonitor.services.history_service import HistoryService


@pytest.fixture
def history_service(tmp_path):
    """Создаёт изолированную временную базу для тестов."""

    database_path = tmp_path / "test.db"

    database = create_database(
        f"sqlite+pysqlite:///{database_path.as_posix()}"
    )
    database.initialize()

    repository = HistoryRepository(database.session_factory)
    service = HistoryService(repository)

    yield service

    database.close()


def create_snapshot(
    timestamp: datetime,
    cpu_usage: float = 25.0,
    ram_used: int = 8000,
    ram_total: int = 16000,
    gpu: GPUInfo | None = None,
) -> SystemSnapshot:
    """Создаёт тестовый снимок системы."""

    return SystemSnapshot(
        timestamp=timestamp,
        cpu=CPUInfo(cpu_usage=cpu_usage),
        cpu_static=CPUStaticInfo(
            name="Test CPU",
            physical_cores=6,
            logical_cores=12,
            min_frequency=2200.0,
            max_frequency=4400.0,
            l3_cache=32,
        ),
        ram=RAMInfo(
            ram_used=ram_used,
            ram_total=ram_total,
        ),
        ram_static=RAMStaticInfo(
            modules=[
                RAMModuleInfo(
                    capacity=16000,
                    speed=3200,
                    configured_speed=3200,
                    manufacturer="Test",
                    part_number="TEST-001",
                )
            ]
        ),
        disks=[
            DiskInfo(
                device="C:",
                mountpoint="C:\\",
                total=100000,
                used=60000,
                free=40000,
                percent=60.0,
            )
        ],
        gpu=gpu,
    )


def test_save_snapshot(history_service):
    """Проверяет сохранение снимка системы."""

    timestamp = datetime.now()

    snapshot = create_snapshot(
        timestamp=timestamp,
        gpu=GPUInfo(
            name="RTX 5060",
            gpu_usage=45.0,
            vram_used=2000,
            vram_total=8000,
        ),
    )

    history_service.save_snapshot(snapshot)

    records = history_service.get_history()

    assert len(records) == 1

    record = records[0]

    assert record.timestamp == timestamp
    assert record.cpu_usage == 25.0
    assert record.ram_used == 8000
    assert record.ram_total == 16000
    assert record.gpu_name == "RTX 5060"
    assert record.gpu_usage == 45.0
    assert record.vram_used == 2000
    assert record.vram_total == 8000
    assert record.disks[0]["device"] == "C:"


def test_save_snapshot_without_gpu(history_service):
    """Проверяет сохранение снимка без доступной видеокарты."""

    snapshot = create_snapshot(datetime.now())

    history_service.save_snapshot(snapshot)

    record = history_service.get_history()[0]

    assert record.gpu_name is None
    assert record.gpu_usage is None
    assert record.vram_used is None
    assert record.vram_total is None


def test_get_history_order(history_service):
    """Проверяет хронологический порядок записей."""

    now = datetime.now()

    for seconds in (10, 20, 30):
        history_service.save_snapshot(
            create_snapshot(now + timedelta(seconds=seconds))
        )

    records = history_service.get_history()

    timestamps = [record.timestamp for record in records]

    assert timestamps == sorted(timestamps)


def test_get_history_with_limit(history_service):
    """Проверяет ограничение количества записей."""

    now = datetime.now()

    for seconds in range(5):
        history_service.save_snapshot(
            create_snapshot(now + timedelta(seconds=seconds))
        )

    records = history_service.get_history(limit=2)

    assert len(records) == 2
    assert records[0].timestamp == now + timedelta(seconds=3)
    assert records[1].timestamp == now + timedelta(seconds=4)


def test_get_history_by_period(history_service):
    """Проверяет фильтрацию истории по времени."""

    now = datetime.now()

    for seconds in range(5):
        history_service.save_snapshot(
            create_snapshot(now + timedelta(seconds=seconds))
        )

    records = history_service.get_history(
        start=now + timedelta(seconds=1),
        end=now + timedelta(seconds=3),
    )

    assert len(records) == 3


def test_get_statistics(history_service):
    """Проверяет расчёт статистики."""

    now = datetime.now()

    history_service.save_snapshot(
        create_snapshot(
            now,
            cpu_usage=20.0,
            ram_used=8000,
            gpu=GPUInfo("RTX 5060", 30.0, 2000, 8000),
        )
    )

    history_service.save_snapshot(
        create_snapshot(
            now + timedelta(seconds=5),
            cpu_usage=40.0,
            ram_used=12000,
            gpu=GPUInfo("RTX 5060", 70.0, 4000, 8000),
        )
    )

    statistics = history_service.get_statistics()

    assert statistics.cpu_usage is not None
    assert statistics.cpu_usage.average == 30.0
    assert statistics.cpu_usage.minimum == 20.0
    assert statistics.cpu_usage.maximum == 40.0

    assert statistics.ram_usage is not None
    assert statistics.ram_usage.average == 62.5
    assert statistics.ram_usage.minimum == 50.0
    assert statistics.ram_usage.maximum == 75.0

    assert statistics.gpu_usage is not None
    assert statistics.gpu_usage.average == 50.0
    assert statistics.gpu_usage.minimum == 30.0
    assert statistics.gpu_usage.maximum == 70.0


def test_statistics_without_gpu(history_service):
    """Проверяет статистику, когда GPU недоступна."""

    history_service.save_snapshot(
        create_snapshot(datetime.now())
    )

    statistics = history_service.get_statistics()

    assert statistics.cpu_usage is not None
    assert statistics.ram_usage is not None
    assert statistics.gpu_usage is None


def test_statistics_without_records(history_service):
    """Проверяет результат при пустой истории."""

    statistics = history_service.get_statistics()

    assert statistics.cpu_usage is None
    assert statistics.ram_usage is None
    assert statistics.gpu_usage is None


def test_delete_before(history_service):
    """Проверяет удаление старых записей."""

    now = datetime.now()

    for seconds in range(5):
        history_service.save_snapshot(
            create_snapshot(now + timedelta(seconds=seconds))
        )

    deleted = history_service.delete_before(
        now + timedelta(seconds=3)
    )

    records = history_service.get_history()

    assert deleted == 3
    assert len(records) == 2
    assert records[0].timestamp == now + timedelta(seconds=3)


def test_get_history_with_zero_limit(history_service):
    """Проверяет обработку нулевого лимита."""

    history_service.save_snapshot(
        create_snapshot(datetime.now())
    )

    assert history_service.get_history(limit=0) == []

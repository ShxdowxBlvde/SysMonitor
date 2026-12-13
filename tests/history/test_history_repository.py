from datetime import datetime

from sysmonitor.core.models import DiskInfo, GPUInfo


def test_save_and_get_history(repository, snapshot_factory):
    timestamp = datetime(2026, 12, 1, 12, 0, 0)
    snapshot = snapshot_factory(
        timestamp=timestamp,
        cpu_usage=37.5,
        ram_used=8_000,
        ram_total=16_000,
        gpu=GPUInfo("Test GPU", 42.0, 2_000, 8_000),
        disks=[
            DiskInfo(
                device="C:",
                mountpoint="C:\\",
                total=500_000,
                used=250_000,
                free=250_000,
                percent=50.0,
            )
        ],
    )

    repository.save(snapshot)
    records = repository.get_history()

    assert len(records) == 1
    record = records[0]
    assert record.timestamp == timestamp
    assert record.cpu_usage == 37.5
    assert record.ram_used == 8_000
    assert record.ram_total == 16_000
    assert record.gpu_name == "Test GPU"
    assert record.gpu_usage == 42.0
    assert record.vram_used == 2_000
    assert record.vram_total == 8_000
    assert record.disks == [
        {
            "device": "C:",
            "mountpoint": "C:\\",
            "total": 500_000,
            "used": 250_000,
            "free": 250_000,
            "percent": 50.0,
        }
    ]


def test_save_snapshot_without_gpu_stores_null_gpu_fields(
    repository,
    snapshot_factory,
):
    repository.save(snapshot_factory(gpu=None))

    record = repository.get_history()[0]

    assert record.gpu_name is None
    assert record.gpu_usage is None
    assert record.vram_used is None
    assert record.vram_total is None


def test_get_history_filters_start_and_end(
    repository,
    three_snapshots,
):
    for snapshot in three_snapshots:
        repository.save(snapshot)

    start = datetime(2026, 12, 1, 12, 1, 0)
    end = datetime(2026, 12, 1, 12, 2, 0)

    records = repository.get_history(start=start, end=end)

    assert [record.cpu_usage for record in records] == [40.0, 60.0]


def test_get_history_returns_chronological_order(
    repository,
    three_snapshots,
):
    for snapshot in reversed(three_snapshots):
        repository.save(snapshot)

    records = repository.get_history()

    assert [record.cpu_usage for record in records] == [20.0, 40.0, 60.0]


def test_get_history_limit_returns_latest_records_in_chronological_order(
    repository,
    three_snapshots,
):
    for snapshot in three_snapshots:
        repository.save(snapshot)

    records = repository.get_history(limit=2)

    assert [record.cpu_usage for record in records] == [40.0, 60.0]


def test_get_history_with_non_positive_limit_returns_empty_list(
    repository,
    three_snapshots,
):
    for snapshot in three_snapshots:
        repository.save(snapshot)

    assert repository.get_history(limit=0) == []
    assert repository.get_history(limit=-1) == []


def test_delete_before_removes_only_older_records(
    repository,
    three_snapshots,
):
    for snapshot in three_snapshots:
        repository.save(snapshot)

    deleted_count = repository.delete_before(
        datetime(2026, 12, 1, 12, 2, 0)
    )

    assert deleted_count == 2
    assert [record.cpu_usage for record in repository.get_history()] == [60.0]


def test_delete_all_removes_every_record(repository, three_snapshots):
    for snapshot in three_snapshots:
        repository.save(snapshot)

    deleted_count = repository.delete_all()

    assert deleted_count == 3
    assert repository.get_history() == []


def test_delete_all_on_empty_database_returns_zero(repository):
    assert repository.delete_all() == 0

import pytest
from unittest.mock import Mock, patch

from sysmonitor.collectors.disk_collector import DiskCollector
from sysmonitor.core.models import DiskInfo

@pytest.fixture
def mock_partitions():
    partition_c = Mock()
    partition_c.device = "C:\\"
    partition_c.mountpoint = "C:\\"

    partition_d = Mock()
    partition_d.device = "D:\\"
    partition_d.mountpoint = "D:\\"

    return [partition_c, partition_d]

@pytest.fixture
def mock_disk_usage():
    def create_usage(total, used, free, percent):
        usage = Mock()
        usage.total = total
        usage.used = used
        usage.free = free
        usage.percent = percent
        return usage

    return create_usage

def test_collect(mock_partitions, mock_disk_usage):
    collector = DiskCollector()

    expected_disk = DiskInfo(
        device="C:\\",
        mountpoint="C:\\",
        total=500,
        used=250,
        free=250,
        percent=50.0,
    )

    with patch(
        "sysmonitor.collectors.disk_collector.psutil.disk_partitions",
        return_value=[mock_partitions[0]],
    ), patch(
        "sysmonitor.collectors.disk_collector.psutil.disk_usage",
        return_value=mock_disk_usage(
            total=500 * 1024**2,
            used=250 * 1024**2,
            free=250 * 1024**2,
            percent=50.0,
        ),
    ):
        result = collector.collect()

    assert result == [expected_disk]


def test_collect_multiple_disks(mock_partitions, mock_disk_usage):
    collector = DiskCollector()

    expected_disks =[
        DiskInfo(
            device="C:\\",
            mountpoint="C:\\",
            total=500,
            used=250,
            free=250,
            percent=50.0,
        ),
        DiskInfo(
            device="D:\\",
            mountpoint="D:\\",
            total=1000,
            used=200,
            free=800,
            percent=20.0,
        ),
    ]
    usage_side_effect = [
        mock_disk_usage(
            total = 500 * 1024 ** 2,
            used = 250 * 1024 ** 2,
            free = 250 * 1024 ** 2,
            percent = 50.0
        ),
        mock_disk_usage(
            total = 1000 * 1024 ** 2,
            used = 200 * 1024 ** 2,
            free = 800 * 1024 ** 2,
            percent = 20.0
        ),
    ]
    with patch(
        "sysmonitor.collectors.disk_collector.psutil.disk_partitions",
        return_value = mock_partitions[:2]
    ), patch(
        "sysmonitor.collectors.disk_collector.psutil.disk_usage",
        side_effect = usage_side_effect,
    ):
        result = collector.collect()

    assert result == expected_disks

@pytest.mark.parametrize("exception", [PermissionError("Acsess denied"), OSError("Device not ready")])
def test_collect_unvailable_disk(mock_partitions, mock_disk_usage, exception):
    collector = DiskCollector()

    expected_disks = [
        DiskInfo(
            device="C:\\",
            mountpoint="C:\\",
            total=500,
            used=250,
            free=250,
            percent=50.0,
        )
    ]

    usage_side_effect = [
        mock_disk_usage(
            total = 500 * 1024 ** 2,
            used = 250 * 1024 ** 2,
            free = 250 * 1024 ** 2,
            percent = 50.0,
        ),
        exception,
    ]

    with patch(
        "sysmonitor.collectors.disk_collector.psutil.disk_partitions",
        return_value = mock_partitions[:2]
    ), patch(
        "sysmonitor.collectors.disk_collector.psutil.disk_usage",
        side_effect = usage_side_effect,
    ):
        result = collector.collect()

    assert result == expected_disks


def test_collect_empty_partitions():
    collector = DiskCollector()
    with patch(
        "sysmonitor.collectors.disk_collector.psutil.disk_partitions",
        return_value = []
    ), patch(
        "sysmonitor.collectors.disk_collector.psutil.disk_usage",
    ) as mock_usage:
        
        result = collector.collect()
    assert result == []
    mock_usage.assert_not_called()

def test_collect_disk_usage_error(mock_partitions):
    collector = DiskCollector()
    with patch(
        "sysmonitor.collectors.disk_collector.psutil.disk_partitions",
        return_value = mock_partitions,
    ), patch(
        "sysmonitor.collectors.disk_collector.psutil.disk_usage",
        side_effect = OSError("Acsess denied"),
    ):
        result = collector.collect()

    assert result == []
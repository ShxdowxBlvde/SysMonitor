from unittest.mock import Mock, patch

import pynvml as nvml
import pytest

from sysmonitor.collectors.gpu_collector import GPUCollector
from sysmonitor.core.exceptions import GPUUnavailableError
from sysmonitor.core.models import GPUInfo


@pytest.fixture
def collector() -> GPUCollector:
    return GPUCollector()


def test_start(collector: GPUCollector) -> None:
    handle = Mock()

    with (
        patch("sysmonitor.collectors.gpu_collector.nvml.nvmlInit") as mock_init,
        patch(
            "sysmonitor.collectors.gpu_collector.nvml.nvmlDeviceGetHandleByIndex",
            return_value=handle,
        ) as mock_get_handle,
    ):
        collector.start()

    mock_init.assert_called_once()
    mock_get_handle.assert_called_once_with(0)

    assert collector._initialized is True
    assert collector._handle == handle


def test_start_error(collector: GPUCollector) -> None:
    handle_error = nvml.NVMLError(999)

    with (
        patch("sysmonitor.collectors.gpu_collector.nvml.nvmlInit") as mock_init,
        patch(
            "sysmonitor.collectors.gpu_collector.nvml.nvmlDeviceGetHandleByIndex",
            side_effect=handle_error,
        ),
        patch("sysmonitor.collectors.gpu_collector.nvml.nvmlShutdown") as mock_shutdown,
        pytest.raises(GPUUnavailableError),
    ):
        collector.start()

    mock_init.assert_called_once()
    mock_shutdown.assert_called_once()

    assert collector._initialized is False
    assert collector._handle is None


def test_collect_without_start(collector: GPUCollector) -> None:
    with pytest.raises(GPUUnavailableError):
        collector.collect()


def test_collect(collector: GPUCollector) -> None:
    collector._initialized = True
    collector._handle = Mock()

    utilization = Mock(gpu=25)
    memory = Mock(
        used=2 * 1024**3,
        total=8 * 1024**3,
    )

    with (
        patch(
            "sysmonitor.collectors.gpu_collector.nvml.nvmlDeviceGetName",
            return_value="NVIDIA GeForce RTX 5060",
        ),
        patch(
            "sysmonitor.collectors.gpu_collector.nvml.nvmlDeviceGetUtilizationRates",
            return_value=utilization,
        ),
        patch(
            "sysmonitor.collectors.gpu_collector.nvml.nvmlDeviceGetMemoryInfo",
            return_value=memory,
        ),
    ):
        result = collector.collect()

    assert result == GPUInfo(
        name="NVIDIA GeForce RTX 5060",
        gpu_usage=25,
        vram_used=2048,
        vram_total=8192,
    )


def test_collect_error(collector: GPUCollector) -> None:
    collector._initialized = True
    collector._handle = Mock()

    with (
        patch(
            "sysmonitor.collectors.gpu_collector.nvml.nvmlDeviceGetName",
            side_effect=nvml.NVMLError(999),
        ),
        pytest.raises(GPUUnavailableError),
    ):
        collector.collect()


def test_stop(collector: GPUCollector) -> None:
    collector._initialized = True
    collector._handle = Mock()

    with patch(
        "sysmonitor.collectors.gpu_collector.nvml.nvmlShutdown"
    ) as mock_shutdown:
        collector.stop()

    mock_shutdown.assert_called_once()

    assert collector._initialized is False
    assert collector._handle is None


def test_stop_without_start(collector: GPUCollector) -> None:
    with patch(
        "sysmonitor.collectors.gpu_collector.nvml.nvmlShutdown"
    ) as mock_shutdown:
        collector.stop()

    mock_shutdown.assert_not_called()

    assert collector._initialized is False
    assert collector._handle is None

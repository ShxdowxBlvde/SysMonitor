import json
import subprocess
from unittest.mock import Mock, patch

import pytest

from sysmonitor.collectors.ram_specs_collector import RAMSpecsCollector
from sysmonitor.core.exceptions import CollectorError
from sysmonitor.core.models import RAMStaticInfo


@pytest.fixture
def collector() -> RAMSpecsCollector:
    return RAMSpecsCollector()


@patch("sysmonitor.collectors.ram_specs_collector.subprocess.run")
def test_collect_single_module(
    mock_run: Mock,
    collector: RAMSpecsCollector,
) -> None:
    mock_run.return_value = Mock(
        stdout=json.dumps(
            {
                "Capacity": 8 * 1024**3,
                "Speed": 3200,
                "ConfiguredClockSpeed": 3200,
                "Manufacturer": "Kingston",
                "PartNumber": "KF3200C16D4/8GX",
            }
        )
    )

    result = collector.collect()

    assert isinstance(result, RAMStaticInfo)
    assert len(result.modules) == 1

    module = result.modules[0]

    assert module.capacity == 8 * 1024**3
    assert module.speed == 3200
    assert module.configured_speed == 3200
    assert module.manufacturer == "Kingston"
    assert module.part_number == "KF3200C16D4/8GX"


@patch("sysmonitor.collectors.ram_specs_collector.subprocess.run")
def test_collect_multiple_modules(
    mock_run: Mock,
    collector: RAMSpecsCollector,
) -> None:
    mock_run.return_value = Mock(
        stdout=json.dumps(
            [
                {
                    "Capacity": 8 * 1024**3,
                    "Speed": 3200,
                    "ConfiguredClockSpeed": 3200,
                    "Manufacturer": "Kingston",
                    "PartNumber": "KF3200C16D4/8GX",
                },
                {
                    "Capacity": 8 * 1024**3,
                    "Speed": 3200,
                    "ConfiguredClockSpeed": 3200,
                    "Manufacturer": "Kingston",
                    "PartNumber": "KF3200C16D4/8GX",
                },
            ]
        )
    )

    result = collector.collect()

    assert len(result.modules) == 2
    assert result.modules[0].capacity == 8 * 1024**3
    assert result.modules[1].capacity == 8 * 1024**3
    assert result.modules[0].manufacturer == "Kingston"
    assert result.modules[1].manufacturer == "Kingston"


@patch("sysmonitor.collectors.ram_specs_collector.subprocess.run")
def test_collect_empty_result(
    mock_run: Mock,
    collector: RAMSpecsCollector,
) -> None:
    mock_run.return_value = Mock(stdout="")

    result = collector.collect()

    assert isinstance(result, RAMStaticInfo)
    assert result.modules == []


@patch("sysmonitor.collectors.ram_specs_collector.subprocess.run")
def test_collect_missing_optional_fields(
    mock_run: Mock,
    collector: RAMSpecsCollector,
) -> None:
    mock_run.return_value = Mock(
        stdout=json.dumps(
            {
                "Capacity": 8 * 1024**3,
                "Speed": 3200,
            }
        )
    )

    result = collector.collect()

    assert isinstance(result, RAMStaticInfo)
    assert len(result.modules) == 1

    module = result.modules[0]

    assert module.capacity == 8 * 1024**3
    assert module.speed == 3200
    assert module.configured_speed is None
    assert module.manufacturer is None
    assert module.part_number is None


@patch("sysmonitor.collectors.ram_specs_collector.subprocess.run")
def test_collect_powershell_error(
    mock_run: Mock,
    collector: RAMSpecsCollector,
) -> None:
    mock_run.side_effect = subprocess.CalledProcessError(
        returncode=1,
        cmd="powershell.exe",
    )

    with pytest.raises(CollectorError):
        collector.collect()


@patch("sysmonitor.collectors.ram_specs_collector.subprocess.run")
def test_collect_invalid_json(
    mock_run: Mock,
    collector: RAMSpecsCollector,
) -> None:
    mock_run.return_value = Mock(stdout="not valid json")

    with pytest.raises(CollectorError):
        collector.collect()


@pytest.mark.parametrize(
    "stdout",
    [
        '"invalid data"',
        "123",
        "true",
    ],
)
@patch("sysmonitor.collectors.ram_specs_collector.subprocess.run")
def test_collect_invalid_data(
    mock_run: Mock,
    collector: RAMSpecsCollector,
    stdout: str,
) -> None:
    mock_run.return_value = Mock(stdout=stdout)

    with pytest.raises(CollectorError):
        collector.collect()


@patch("sysmonitor.collectors.ram_specs_collector.subprocess.run")
def test_collect_missing_capacity(
    mock_run: Mock,
    collector: RAMSpecsCollector,
) -> None:
    mock_run.return_value = Mock(stdout='{"Speed": 3200, "Manufacturer": "Kingston"}')

    with pytest.raises(CollectorError):
        collector.collect()

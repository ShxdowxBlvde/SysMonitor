from typing import TypeAlias
from unittest.mock import Mock

import pytest

from sysmonitor.core.exceptions import GPUUnavailableError
from sysmonitor.core.models import (
    CPUInfo,
    CPUStaticInfo,
    DiskInfo,
    GPUInfo,
    RAMInfo,
    RAMModuleInfo,
    RAMStaticInfo,
)
from sysmonitor.services.monitoring_service import MonitoringService

MonitoringSetup: TypeAlias = tuple[
    MonitoringService,
    Mock,
    Mock,
    Mock,
    Mock,
    Mock,
    Mock,
]


@pytest.fixture
def monitoring_setup() -> MonitoringSetup:
    cpu_collector = Mock()
    cpu_specs_collector = Mock()
    ram_collector = Mock()
    ram_specs_collector = Mock()
    disk_collector = Mock()
    gpu_collector = Mock()

    cpu_collector.collect.return_value = CPUInfo(cpu_usage=25.0)
    cpu_specs_collector.collect.return_value = CPUStaticInfo(
        name="AMD Ryzen 5 5600X",
        physical_cores=6,
        logical_cores=12,
        min_frequency=None,
        max_frequency=3701.0,
        l3_cache=None,
    )

    ram_collector.collect.return_value = RAMInfo(ram_used=8000, ram_total=16000)

    ram_specs_collector.collect.return_value = RAMStaticInfo(
        modules=[
            RAMModuleInfo(
                capacity=8 * 1024**3,
                speed=3200,
                configured_speed=3200,
                manufacturer="Kingston",
                part_number="KF3200C16D4/8GX",
            ),
            RAMModuleInfo(
                capacity=8 * 1024**3,
                speed=3200,
                configured_speed=3200,
                manufacturer="Kingston",
                part_number="KF3200C16D4/8GX",
            ),
        ]
    )

    disk_collector.collect.return_value = [
        DiskInfo(
            device="C:\\",
            mountpoint="C:\\",
            total=500000,
            used=250000,
            free=250000,
            percent=50.0,
        )
    ]

    gpu_collector.collect.return_value = GPUInfo(
        name="NVIDIA GeForce RTX 5060",
        gpu_usage=10.0,
        vram_used=2000,
        vram_total=8000,
    )

    service = MonitoringService(
        cpu_collector=cpu_collector,
        cpu_specs_collector=cpu_specs_collector,
        ram_collector=ram_collector,
        ram_specs_collector=ram_specs_collector,
        disk_collector=disk_collector,
        gpu_collector=gpu_collector,
    )

    return (
        service,
        cpu_collector,
        cpu_specs_collector,
        ram_collector,
        ram_specs_collector,
        disk_collector,
        gpu_collector,
    )


def test_start(monitoring_setup: MonitoringSetup) -> None:
    (
        service,
        cpu_collector,
        cpu_specs_collector,
        _,
        ram_specs_collector,
        _,
        gpu_collector,
    ) = monitoring_setup

    service.start()

    cpu_collector.start.assert_called_once()
    cpu_specs_collector.collect.assert_called_once()
    ram_specs_collector.collect.assert_called_once()
    gpu_collector.start.assert_called_once()


def test_collect(monitoring_setup: MonitoringSetup) -> None:
    (
        service,
        cpu_collector,
        cpu_specs_collector,
        ram_collector,
        ram_specs_collector,
        disk_collector,
        gpu_collector,
    ) = monitoring_setup

    service.start()
    snapshot = service.collect()

    cpu_collector.collect.assert_called_once()
    cpu_specs_collector.collect.assert_called_once()
    ram_collector.collect.assert_called_once()
    ram_specs_collector.collect.assert_called_once()
    disk_collector.collect.assert_called_once()
    gpu_collector.collect.assert_called_once()

    assert snapshot.cpu.cpu_usage == 25.0
    assert snapshot.cpu_static.name == "AMD Ryzen 5 5600X"
    assert snapshot.cpu_static.physical_cores == 6
    assert snapshot.cpu_static.logical_cores == 12
    assert snapshot.ram.ram_total == 16000
    assert snapshot.disks == disk_collector.collect.return_value
    assert snapshot.gpu is not None
    assert snapshot.gpu.name == "NVIDIA GeForce RTX 5060"
    assert snapshot.ram.ram_used == 8000
    assert snapshot.gpu.gpu_usage == 10.0
    assert len(snapshot.ram_static.modules) == 2
    assert snapshot.ram_static.modules[0].speed == 3200
    assert snapshot.ram_static.modules[0].capacity == 8 * 1024**3
    assert snapshot.ram_static.modules[0].manufacturer == "Kingston"
    assert snapshot.ram_static.modules[1].part_number == "KF3200C16D4/8GX"


def test_gpu_collect_error(monitoring_setup: MonitoringSetup) -> None:
    service, cpu_collector, _, ram_collector, _, _, gpu_collector = monitoring_setup

    gpu_collector.collect.side_effect = GPUUnavailableError("Тестовая ошибка GPU")

    service.start()
    snapshot = service.collect()

    cpu_collector.collect.assert_called_once()
    ram_collector.collect.assert_called_once()
    gpu_collector.collect.assert_called_once()

    assert snapshot.gpu is None
    assert snapshot.cpu.cpu_usage == 25.0
    assert snapshot.ram.ram_used == 8000
    assert snapshot.ram.ram_total == 16000


def test_gpu_start_error(monitoring_setup: MonitoringSetup) -> None:
    service, cpu_collector, _, ram_collector, _, _, gpu_collector = monitoring_setup

    gpu_collector.start.side_effect = GPUUnavailableError("Видеокарта не найдена")

    service.start()
    snapshot = service.collect()

    cpu_collector.collect.assert_called_once()
    ram_collector.collect.assert_called_once()
    gpu_collector.collect.assert_not_called()

    assert snapshot.gpu is None
    assert snapshot.cpu.cpu_usage == 25.0
    assert snapshot.ram.ram_used == 8000
    assert snapshot.ram.ram_total == 16000


def test_gpu_disconnect_during_work(monitoring_setup: MonitoringSetup) -> None:
    service, cpu_collector, _, ram_collector, _, disk_collector, gpu_collector = (
        monitoring_setup
    )

    valid_gpu_info = gpu_collector.collect.return_value
    gpu_collector.collect.side_effect = [
        valid_gpu_info,
        GPUUnavailableError("Видеокарта отключилась во время работы"),
    ]

    service.start()

    snapshot1 = service.collect()
    assert snapshot1.gpu == valid_gpu_info
    assert snapshot1.cpu.cpu_usage == 25.0
    assert snapshot1.ram.ram_used == 8000
    assert snapshot1.ram.ram_total == 16000

    snapshot2 = service.collect()
    assert snapshot2.gpu is None
    assert snapshot2.cpu.cpu_usage == 25.0
    assert snapshot2.ram.ram_used == 8000
    assert snapshot2.ram.ram_total == 16000

    snapshot3 = service.collect()
    assert snapshot3.gpu is None
    assert snapshot3.cpu.cpu_usage == 25.0
    assert snapshot3.ram.ram_used == 8000
    assert snapshot3.ram.ram_total == 16000

    assert gpu_collector.collect.call_count == 2
    assert ram_collector.collect.call_count == 3
    assert disk_collector.collect.call_count == 3
    assert cpu_collector.collect.call_count == 3


def test_stop(monitoring_setup: MonitoringSetup) -> None:
    service, _, _, _, _, _, gpu_collector = monitoring_setup

    service.start()
    service.stop()

    gpu_collector.stop.assert_called_once()


def test_cpu_specs_collected_only_once(monitoring_setup: MonitoringSetup) -> None:
    (
        service,
        _,
        cpu_specs_collector,
        _,
        _,
        _,
        _,
    ) = monitoring_setup

    service.start()

    service.collect()
    service.collect()
    service.collect()

    cpu_specs_collector.collect.assert_called_once()


def test_ram_specs_collected_only_once(monitoring_setup: MonitoringSetup) -> None:
    (
        service,
        _,
        _,
        _,
        ram_specs_collector,
        _,
        _,
    ) = monitoring_setup

    service.start()

    service.collect()
    service.collect()
    service.collect()

    ram_specs_collector.collect.assert_called_once()

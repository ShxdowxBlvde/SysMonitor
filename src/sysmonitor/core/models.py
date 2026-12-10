from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class CPUInfo:
    """Информация о процессоре"""

    cpu_usage: float


@dataclass
class CPUStaticInfo:
    name: str
    physical_cores: int | None
    logical_cores: int | None
    min_frequency: float | None
    max_frequency: float | None
    l3_cache: int | None


@dataclass
class RAMInfo:
    """Информация о RAM"""

    ram_used: int
    ram_total: int


@dataclass
class RAMModuleInfo:
    capacity: int
    speed: int | None
    configured_speed: int | None
    manufacturer: str | None
    part_number: str | None


@dataclass
class RAMStaticInfo:
    modules: list[RAMModuleInfo]


@dataclass
class GPUInfo:
    name: str
    gpu_usage: float
    vram_used: int
    vram_total: int


@dataclass
class DiskInfo:
    device: str
    mountpoint: str
    total: int
    used: int
    free: int
    percent: float


@dataclass
class SystemSnapshot:
    timestamp: datetime
    cpu: CPUInfo
    cpu_static: CPUStaticInfo
    ram: RAMInfo
    ram_static: RAMStaticInfo
    disks: list[DiskInfo]
    gpu: GPUInfo | None

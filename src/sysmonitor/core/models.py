from datetime import datetime
from dataclasses import dataclass



@dataclass
class CPUInfo:
    """Информация о процессоре"""
    cpu_usage: float

@dataclass
class RAMInfo:
    """Информация о RAM"""
    ram_used: int
    ram_total: int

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
    ram: RAMInfo
    disks: list[DiskInfo]
    gpu: GPUInfo | None
    

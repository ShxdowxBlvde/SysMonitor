from typing import Protocol, TypeVar
from models import CPUInfo
import psutil

T = TypeVar("T")

class Collector(Protocol[T]):
    def collect(self) -> T: ...

class CPUCollector:
    def collect(self) -> CPUInfo:
        
        return CPUInfo(
            cpu_usage = psutil.cpu_percent(interval=1)
            )

collector = CPUCollector()
result = collector.collect()
print(result)
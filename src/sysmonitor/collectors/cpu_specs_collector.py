import cpuinfo
import psutil

from sysmonitor.core.models import CPUStaticInfo

class CPUSpecsCollector:
    """Сбор постоянных характеристик процессора"""
    def collect(self) -> CPUStaticInfo:
        cpu_info = cpuinfo.get_cpu_info()
        frequency = psutil.cpu_freq()

        return CPUStaticInfo(
            name=cpu_info.get("brand_raw", "Unknown"),
            physical_cores=psutil.cpu_count(logical=False),
            logical_cores=psutil.cpu_count(logical=True),
            min_frequency=(
                frequency.min if frequency and frequency.min > 0 else None
            ),
            max_frequency=(
                frequency.max if frequency and frequency.max > 0 else None
            ),
            l3_cache=cpu_info.get("L3_cache_size"),
        )
from sysmonitor.core.interfaces import Collector
from sysmonitor.core.models import CPUInfo
import psutil

class CPUCollector:
    def collect(self) -> CPUInfo:
        
        return CPUInfo(
            cpu_usage = psutil.cpu_percent(interval=None)
            )
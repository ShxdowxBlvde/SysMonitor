from sysmonitor.core.interfaces import Collector
from sysmonitor.core.models import RAMInfo
import psutil

class RAMCollector:
    def collect(self) -> RAMInfo:
        memory = psutil.virtual_memory()

        return RAMInfo(
            ram_used=memory.used // (1024**2),
            ram_total=memory.total // (1024**2),
        )
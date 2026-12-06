import psutil

from sysmonitor.core.models import CPUInfo


class CPUCollector:
    def start(self) -> None:
        psutil.cpu_percent(interval=None)

    def collect(self) -> CPUInfo:

        return CPUInfo(cpu_usage=psutil.cpu_percent(interval=None))

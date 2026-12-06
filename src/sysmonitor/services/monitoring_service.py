from sysmonitor.collectors.cpu_collector import CPUCollector
from sysmonitor.collectors.ram_collector import RAMCollector
from sysmonitor.collectors.gpu_collector import GPUCollector
from sysmonitor.collectors.disk_collector import DiskCollector
from sysmonitor.core.models import SystemSnapshot
from sysmonitor.core.exceptions import GPUUnavailableError
from datetime import datetime
import pynvml as nvml
import psutil


class MonitoringService:
    def __init__(
        self,
        cpu_collector: CPUCollector,
        ram_collector: RAMCollector,
        gpu_collector: GPUCollector,
        disk_collector: DiskCollector,

    ) -> None:
        self.cpu_collector = cpu_collector
        self.ram_collector = ram_collector
        self.gpu_collector = gpu_collector
        self.disk_collector = disk_collector
        self._gpu_available = False

    def start(self) -> None:
        self.cpu_collector.start()

        try:
            self.gpu_collector.start()
            self._gpu_available = True

        except GPUUnavailableError as error:
            print(f"Не удалось инициализировать GPU: {error}")

    def collect(self) -> SystemSnapshot:
        cpu = self.cpu_collector.collect()
        ram = self.ram_collector.collect()
        disks = self.disk_collector.collect()

        gpu = None 

        if self._gpu_available:
            try:
                gpu = self.gpu_collector.collect()
            except GPUUnavailableError as error:
                print(f"GPU стала недоступна: {error}")
                self._gpu_available = False

        return SystemSnapshot(
            timestamp=datetime.now(),
            cpu=cpu,
            ram=ram,
            disks=disks,
            gpu=gpu,
        )

    def stop(self) -> None:
        self.gpu_collector.stop()
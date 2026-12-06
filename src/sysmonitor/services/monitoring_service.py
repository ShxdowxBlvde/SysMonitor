from sysmonitor.collectors.cpu_collector import CPUCollector
from sysmonitor.collectors.ram_collector import RAMCollector
from sysmonitor.collectors.gpu_collector import GPUCollector
from sysmonitor.collectors.disk_collector import DiskCollector
from sysmonitor.collectors.cpu_specs_collector import CPUSpecsCollector
from sysmonitor.collectors.ram_specs_collector import RAMSpecsCollector
from sysmonitor.core.models import SystemSnapshot
from sysmonitor.core.exceptions import GPUUnavailableError, CollectorError
from sysmonitor.core.models import CPUStaticInfo, RAMStaticInfo
from datetime import datetime
import pynvml as nvml
import psutil


class MonitoringService:
    def __init__(
        self,
        cpu_collector: CPUCollector,
        cpu_specs_collector: CPUSpecsCollector,
        ram_collector: RAMCollector,
        ram_specs_collector: RAMSpecsCollector,
        gpu_collector: GPUCollector,
        disk_collector: DiskCollector,

    ) -> None:
        self.cpu_collector = cpu_collector
        self.cpu_specs_collector = cpu_specs_collector
        self.ram_collector = ram_collector
        self.ram_specs_collector = ram_specs_collector
        self.gpu_collector = gpu_collector
        self.disk_collector = disk_collector

        self._gpu_available = False
        self._cpu_static_info: CPUStaticInfo | None = None
        self._ram_static_info: RAMStaticInfo | None = None

    def start(self) -> None:
        self._gpu_available = False

        self.cpu_collector.start()
        self._cpu_static_info = self.cpu_specs_collector.collect()

        try:
            self._ram_static_info = self.ram_specs_collector.collect()

        except CollectorError as error:
            print(f"Не удалось получить характеристики RAM: {error}")
            self._ram_static_info = RAMStaticInfo(modules=[])
  

        try:
            self.gpu_collector.start()
            self._gpu_available = True

        except GPUUnavailableError as error:
            print(f"Не удалось инициализировать GPU: {error}")

    def collect(self) -> SystemSnapshot:
        if self._cpu_static_info is None or self._ram_static_info is None:
            raise RuntimeError("Monitoring service не был запущен")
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
            cpu_static=self._cpu_static_info,
            ram=ram,
            ram_static=self._ram_static_info,
            disks=disks,
            gpu=gpu,
        )

    def stop(self) -> None:
        self.gpu_collector.stop()
        self._gpu_available = False
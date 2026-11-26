from sysmonitor.core.interfaces import Collector
from sysmonitor.core.models import GPUInfo
import pynvml as nvml
from sysmonitor.core.exceptions import GPUUnavailableError

class GPUCollector:
    def __init__(self) -> None:
        self._handle = None
        self._initialized = False

    def start(self) -> None:
        """Инициализирует NVML и получает видеокарту"""
        try:
            nvml.nvmlInit()
            self._initialized = True

            self._handle = nvml.nvmlDeviceGetHandleByIndex(0)

        except nvml.NVMLError as error:
            if self._initialized:
                nvml.nvmlShutdown()
                self._initialized = False

            raise GPUUnavailableError(
                f"Не удалось инициализировать GPU: {error}"
            ) from error

    def collect(self) -> GPUInfo:
        """Получает информацию о видеокарте"""

        if not self._initialized or self._handle is None:
            raise GPUUnavailableError("GPUCollector не инициализирован")
        
        try:
            name = nvml.nvmlDeviceGetName(self._handle)
            gpu_util = nvml.nvmlDeviceGetUtilizationRates(self._handle)
            mem_info = nvml.nvmlDeviceGetMemoryInfo(self._handle)
            return GPUInfo(
                name=name,
                gpu_usage=gpu_util.gpu,
                vram_used=mem_info.used // (1024**2),
                vram_total=mem_info.total // (1024**2),
            )
        except nvml.NVMLError as error:
            raise GPUUnavailableError(
                f"Не удалось получить данные GPU: {error}"
            ) from error


    def stop(self) -> None:
        """Завершает работу с NVML"""
        if self._initialized:
            try:
                nvml.nvmlShutdown()
            finally:
                self._initialized = False
                self._handle = None

import psutil
import pynvml as nvml
from datetime import datetime
from dataclasses import dataclass

now = datetime.now()
current_time = now.strftime("%H:%M:%S")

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
class SystemSnapshot:
    timestamp: datetime
    cpu: CPUInfo
    ram: RAMInfo
    gpu: GPUInfo | None
    


# def initialize_gpu() -> None:

#     nvml.nvmlInit()


# def shutdown_gpu() -> None:
#     nvml.nvmlShutdown()

# def get_gpu_info() -> dict[str, str | int]:
#     """Возвращает информацию о первой видеокарте NVIDIA"""
#     gpu_index = 0
#     try:
#         handle = nvml.nvmlDeviceGetHandleByIndex(gpu_index)
#         name = nvml.nvmlDeviceGetName(handle)
#         gpu_util = nvml.nvmlDeviceGetUtilizationRates(handle)
#         mem_info = nvml.nvmlDeviceGetMemoryInfo(handle)

#         return {
#             "name": name,
#             "gpu_usage": gpu_util.gpu,
#             "vram_total": mem_info.total // (1024**2),
#             "vram_used": mem_info.used // (1024**2),
#             "vram_free": mem_info.free // (1024**2),
#         }
#     except nvml.NVMLError as error:
#         raise RuntimeError(f"Не удалось получить данные GPU: {error}") from error
    
# gpu_info = get_gpu_info()

# """cp_usage = psutil.cpu_percent(interval=1)
# memory = psutil.virtual_memory()
# print(current_time)"""
# print(gpu_info)

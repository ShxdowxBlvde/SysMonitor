class CollectorError(Exception):
    """Ошибка при сборе системных показателей"""


class GPUUnavailableError(CollectorError):
    """Видеокарта NVIDIA или NVML недоступны"""

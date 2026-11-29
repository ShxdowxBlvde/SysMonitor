
import time

from sysmonitor.collectors.cpu_collector import CPUCollector
from sysmonitor.collectors.ram_collector import RAMCollector
from sysmonitor.collectors.gpu_collector import GPUCollector
from sysmonitor.services.monitoring_service import MonitoringService


def main() -> None:
    # Создаём коллекторы
    cpu_collector = CPUCollector()
    ram_collector = RAMCollector()
    gpu_collector = GPUCollector()

    # Создаём сервис
    monitoring_service = MonitoringService(
        cpu_collector=cpu_collector,
        ram_collector=ram_collector,
        gpu_collector=gpu_collector,
    )

    try:
        # Запускаем мониторинг
        monitoring_service.start()

        # Получаем 5 снимков системы
        for i in range(5):
            snapshot = monitoring_service.collect()

            print(f"\n--- Снимок №{i + 1} ---")
            print(f"Время: {snapshot.timestamp.strftime('%H:%M:%S')}")
            print(f"CPU: {snapshot.cpu.cpu_usage}%")
            print(
                f"RAM: {snapshot.ram.ram_used} / "
                f"{snapshot.ram.ram_total} MB"
            )

            if snapshot.gpu is not None:
                print(f"GPU: {snapshot.gpu.name}")
                print(f"Загрузка GPU: {snapshot.gpu.gpu_usage}%")
                print(
                    f"VRAM: {snapshot.gpu.vram_used} / "
                    f"{snapshot.gpu.vram_total} MB"
                )
            else:
                print("GPU: недоступна")

            time.sleep(1)

    finally:
        # Завершаем мониторинг
        monitoring_service.stop()


if __name__ == "__main__":
    main()

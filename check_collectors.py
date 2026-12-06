from sysmonitor.collectors.cpu_collector import CPUCollector
from sysmonitor.collectors.ram_collector import RAMCollector
from sysmonitor.collectors.gpu_collector import GPUCollector
from sysmonitor.collectors.disk_collector import DiskCollector
from sysmonitor.core.exceptions import GPUUnavailableError
from sysmonitor.collectors.cpu_specs_collector import CPUSpecsCollector
from sysmonitor.collectors.ram_specs_collector import RAMSpecsCollector


def main() -> None:
    collector = RAMSpecsCollector()
    ram_info = collector.collect()

    for index, module in enumerate(ram_info.modules, start=1):
        print(f"Модуль RAM #{index}")
        print(f"Объём: {module.capacity // (1024 ** 3)} GB")
        print(f"Частота: {module.speed} MHz")
        print(f"Настроенная частота: {module.configured_speed} MHz")
        print(f"Производитель: {module.manufacturer}")
        print(f"Модель: {module.part_number}")
        print("-" * 30)


    # collector = CPUSpecsCollector()

    # cpu = collector.collect()

    # print(f"Название: {cpu.name}")
    # print(f"Физические ядра: {cpu.physical_cores}")
    # print(f"Потоки: {cpu.logical_cores}")
    # print(f"Минимальная частота: {cpu.min_frequency} MHz")
    # print(f"Максимальная частота: {cpu.max_frequency} MHz")

    # if cpu.l3_cache is not None:
    #     print(f"L3 Cache: {cpu.l3_cache / 1024**2:.2f} MB")
    # else:
    #     print("L3 Cache: информация недоступна")

    # disk_collector = DiskCollector()
    # print("\nDISKS:")

    # disks = disk_collector.collect()

    # for disk in disks:
    #     print(
    #         f"{disk.device} | "
    #         f"Mountpoint: {disk.mountpoint} | "
    #         f"Total: {disk.total} MB | "
    #         f"Used: {disk.used} MB | "
    #         f"Free: {disk.free} MB | "
    #         f"Usage: {disk.percent}%"
    #     )
    # # CPU
    # cpu_collector = CPUCollector()
    # cpu_info = cpu_collector.collect()
    # print("CPU:", cpu_info)

    # # RAM
    # ram_collector = RAMCollector()
    # ram_info = ram_collector.collect()
    # print("RAM:", ram_info)

    # # GPU
    # gpu_collector = GPUCollector()

    # try:
    #     gpu_collector.start()

    #     gpu_info = gpu_collector.collect()
    #     print("GPU:", gpu_info)

    # except GPUUnavailableError as error:
    #     print(f"GPU недоступна: {error}")

    # finally:
    #     gpu_collector.stop()


if __name__ == "__main__":
    main()
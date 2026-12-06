from sysmonitor.collectors.cpu_collector import CPUCollector
from sysmonitor.collectors.ram_collector import RAMCollector
from sysmonitor.collectors.gpu_collector import GPUCollector
from sysmonitor.collectors.disk_collector import DiskCollector
from sysmonitor.core.exceptions import GPUUnavailableError


def main() -> None:
    disk_collector = DiskCollector()
    print("\nDISKS:")

    disks = disk_collector.collect()

    for disk in disks:
        print(
            f"{disk.device} | "
            f"Mountpoint: {disk.mountpoint} | "
            f"Total: {disk.total} MB | "
            f"Used: {disk.used} MB | "
            f"Free: {disk.free} MB | "
            f"Usage: {disk.percent}%"
        )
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
import psutil
from sysmonitor.core.models import DiskInfo

class DiskCollector:

    def collect(self) -> list[DiskInfo]:

        partitions = psutil.disk_partitions()
        disks: list[DiskInfo] = []
        for partition in partitions:
            try:
                disk_usage = psutil.disk_usage(partition.mountpoint)
                disk_info = DiskInfo(
                    device=partition.device,
                    mountpoint=partition.mountpoint,
                    total=disk_usage.total // (1024 ** 2),
                    used=disk_usage.used // (1024 ** 2),
                    free=disk_usage.free // (1024 ** 2),
                    percent=disk_usage.percent,
                )
        
                disks.append(disk_info)

            except (PermissionError, OSError):
                continue
        return disks


        

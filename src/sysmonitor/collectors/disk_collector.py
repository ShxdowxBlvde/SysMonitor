import psutil

from sysmonitor.core.models import DiskInfo


class DiskCollector:
    def collect(self) -> list[DiskInfo]:
        try:
            partitions = psutil.disk_partitions()
        except OSError:
            return []

        disks = []

        for partition in partitions:
            try:
                usage = psutil.disk_usage(partition.mountpoint)
            except (PermissionError, OSError):
                continue

            disks.append(
                DiskInfo(
                    device=partition.device,
                    mountpoint=partition.mountpoint,
                    total=usage.total // (1024**2),
                    used=usage.used // (1024**2),
                    free=usage.free // (1024**2),
                    percent=usage.percent,
                )
            )

        return disks

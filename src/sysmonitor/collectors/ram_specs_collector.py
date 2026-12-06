import json
import subprocess

from sysmonitor.core.models import RAMStaticInfo, RAMModuleInfo
from sysmonitor.core.exceptions import CollectorError


class RAMSpecsCollector:
    """Сбор статических характеристик оперативной памяти"""

    def collect(self) -> RAMStaticInfo:
        command = (
            "Get-CimInstance Win32_PhysicalMemory | "
            "Select-Object Capacity, Speed, ConfiguredClockSpeed, "
            "Manufacturer, PartNumber | "
            "ConvertTo-Json -Compress"
        )

        try:
            result = subprocess.run(
                ["powershell.exe", "-NoProfile", "-Command", command],
                capture_output=True,
                text=True,
                timeout=10,
                check=True,
            )
        except (subprocess.SubprocessError, OSError) as error:
            raise CollectorError(
                f"Не удалось получить характеристики RAM: {error}"
            ) from error

        try:
            data = json.loads(result.stdout)
        except json.JSONDecodeError as error:
            raise CollectorError(
                "Не удалось обработать данные RAM"
            ) from error

        if not data:
            return RAMStaticInfo(modules=[])

        if isinstance(data, dict):
            data = [data]

        modules = []

        for item in data:
            modules.append(
                RAMModuleInfo(
                    capacity=int(item["Capacity"]),
                    speed=item.get("Speed") or None,
                    configured_speed=item.get("ConfiguredClockSpeed") or None,
                    manufacturer=item.get("Manufacturer") or None,
                    part_number=item.get("PartNumber") or None,
                )
            )

        return RAMStaticInfo(modules=modules)

import json
import subprocess

from sysmonitor.core.exceptions import CollectorError
from sysmonitor.core.models import RAMStaticInfo, RAMModuleInfo


class RAMSpecsCollector:
    """Сбор статических характеристик оперативной памяти."""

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

        if not result.stdout.strip():
            return RAMStaticInfo(modules=[])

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

        if not isinstance(data, list):
            raise CollectorError("Некорректный формат данных RAM")

        modules = []

        try:
            for item in data:
                if not isinstance(item, dict):
                    raise CollectorError("Некорректный формат модуля RAM")

                modules.append(
                    RAMModuleInfo(
                        capacity=int(item["Capacity"]),
                        speed=int(item["Speed"]) if item.get("Speed") else None,
                        configured_speed=(
                            int(item["ConfiguredClockSpeed"])
                            if item.get("ConfiguredClockSpeed")
                            else None
                        ),
                        manufacturer=item.get("Manufacturer") or None,
                        part_number=item.get("PartNumber") or None,
                    )
                )
        except (KeyError, TypeError, ValueError) as error:
            raise CollectorError(
                "Не удалось обработать характеристики модуля RAM"
            ) from error

        return RAMStaticInfo(modules=modules)

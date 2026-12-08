
import sys

from PySide6.QtWidgets import QApplication

from sysmonitor.collectors.cpu_collector import CPUCollector
from sysmonitor.collectors.cpu_specs_collector import CPUSpecsCollector
from sysmonitor.collectors.disk_collector import DiskCollector
from sysmonitor.collectors.gpu_collector import GPUCollector
from sysmonitor.collectors.ram_collector import RAMCollector
from sysmonitor.collectors.ram_specs_collector import RAMSpecsCollector
from sysmonitor.services.monitoring_service import MonitoringService
from sysmonitor.ui.main_window import MainWindow
from sysmonitor.ui.styles import get_stylesheet


def main() -> None:
    """Создаёт зависимости и запускает SysMonitor."""

    app = QApplication(sys.argv)
    app.setApplicationName("SysMonitor")
    app.setStyleSheet(get_stylesheet())

    monitoring_service = MonitoringService(
        cpu_collector=CPUCollector(),
        cpu_specs_collector=CPUSpecsCollector(),
        ram_collector=RAMCollector(),
        ram_specs_collector=RAMSpecsCollector(),
        gpu_collector=GPUCollector(),
        disk_collector=DiskCollector(),
    )

    window = MainWindow(monitoring_service)
    window.show()

    sys.exit(app.exec())


if __name__ == "__main__":
    main()


import sys
from datetime import datetime, timedelta

from PySide6.QtWidgets import QApplication

from sysmonitor.collectors.cpu_collector import CPUCollector
from sysmonitor.collectors.cpu_specs_collector import CPUSpecsCollector
from sysmonitor.collectors.disk_collector import DiskCollector
from sysmonitor.collectors.gpu_collector import GPUCollector
from sysmonitor.collectors.ram_collector import RAMCollector
from sysmonitor.collectors.ram_specs_collector import RAMSpecsCollector

from sysmonitor.database.database import create_database

from repositories.history_repository import HistoryRepository

from sysmonitor.services.history_service import HistoryService
from sysmonitor.services.monitoring_service import MonitoringService

from sysmonitor.ui.main_window import MainWindow
from sysmonitor.ui.styles import get_stylesheet


HISTORY_RETENTION_DAYS = 7
MONITORING_INTERVAL = 1000
HISTORY_SAVE_INTERVAL = 5000


def main() -> None:
    """Создаёт зависимости и запускает SysMonitor"""

    app = QApplication(sys.argv)
    app.setApplicationName("SysMonitor")
    app.setStyleSheet(get_stylesheet())

    # Создание базы данных
    database = create_database()

    try:
        database.initialize()

        # Создание репозитория истории
        history_repository = HistoryRepository(
            database.session_factory
        )

        # Создание сервиса истории
        history_service = HistoryService(
            repository=history_repository
        )

        # Удаление записей старше семи дней
        retention_date = datetime.now() - timedelta(
            days=HISTORY_RETENTION_DAYS
        )

        history_service.delete_before(retention_date)

        # Создание сервиса мониторинга
        monitoring_service = MonitoringService(
            cpu_collector=CPUCollector(),
            cpu_specs_collector=CPUSpecsCollector(),
            ram_collector=RAMCollector(),
            ram_specs_collector=RAMSpecsCollector(),
            gpu_collector=GPUCollector(),
            disk_collector=DiskCollector(),
        )

        # Создание главного окна
        window = MainWindow(
            monitoring_service=monitoring_service,
            history_service=history_service,
        )

        window.show()

        # Запуск приложения
        exit_code = app.exec()

    finally:
        # Освобождение подключения к базе после закрытия приложения
        database.close()

    sys.exit(exit_code)


if __name__ == "__main__":
    main()

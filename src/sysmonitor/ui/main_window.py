
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QCloseEvent
from PySide6.QtWidgets import (
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QHBoxLayout,
    QVBoxLayout,
    QWidget,
)

from sysmonitor.services.monitoring_service import MonitoringService
from sysmonitor.ui.controllers.monitoring_controller import (
    MonitoringController,
)

from sysmonitor.ui.pages.cpu_page import CPUPage
from sysmonitor.ui.pages.dashboard_page import DashboardPage
from sysmonitor.ui.pages.gpu_page import GPUPage
from sysmonitor.ui.pages.ram_page import RAMPage
from sysmonitor.ui.pages.disk_page import DiskPage


class MainWindow(QMainWindow):
    """Главное окно приложения SysMonitor"""

    def __init__(self, monitoring_service: MonitoringService) -> None:
        super().__init__()

        self.setWindowTitle("SysMonitor")
        self.setMinimumSize(1000, 650)
        self.resize(1280, 800)

        self._is_closing = False

        self._navigation_buttons: dict[str, QPushButton] = {}
        self._pages: dict[str, QWidget] = {}

        self._dashboard_page: DashboardPage
        self._cpu_page: CPUPage
        self._gpu_page: GPUPage
        self._ram_page: RAMPage
        self._disk_page: DiskPage

        self._stacked_widget: QStackedWidget
        self._page_title: QLabel
        self._page_subtitle: QLabel

        self._page_names: dict[str, str] = {
            "dashboard": "Dashboard",
            "cpu": "CPU",
            "gpu": "GPU",
            "ram": "RAM",
            "disks": "Disks",
            "history": "History",
            "settings": "Settings",
        }

        self._setup_ui()

        self._monitoring_controller = MonitoringController(
            interval=1000,
            parent=self,
        )

        # Подключаем обновление Dashboard
        self._monitoring_controller.snapshot_received.connect(
            self._dashboard_page.update_snapshot
        )

        # Подключаем обновление CPU
        self._monitoring_controller.snapshot_received.connect(
            self._cpu_page.update_snapshot
        )

        # Подключаем обновление GPU
        self._monitoring_controller.snapshot_received.connect(
            self._gpu_page.update_snapshot
        )

        # Подключаем обновление RAM
        self._monitoring_controller.snapshot_received.connect(
            self._ram_page.update_snapshot
        )
        # Подключаем обновление дисков
        self._monitoring_controller.snapshot_received.connect(
            self._disk_page.update_snapshot
        )

        self._monitoring_controller.error_occurred.connect(
            self._handle_monitoring_error
        )

        self._monitoring_controller.monitoring_stopped.connect(
            self._on_monitoring_stopped
        )

        self._monitoring_controller.start(monitoring_service)

    def _setup_ui(self) -> None:
        """Создаёт основную структуру главного окна."""

        central_widget = QWidget()
        central_widget.setObjectName("MainContainer")
        self.setCentralWidget(central_widget)

        main_layout = QHBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        sidebar = self._create_sidebar()
        content = self._create_content_area()

        main_layout.addWidget(sidebar)
        main_layout.addWidget(content, stretch=1)

        self._switch_page("dashboard")

    def _create_sidebar(self) -> QWidget:
        """Создаёт боковую панель навигации"""

        sidebar = QWidget()
        sidebar.setObjectName("Sidebar")
        sidebar.setFixedWidth(220)

        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(16, 24, 16, 20)
        layout.setSpacing(8)

        logo = QLabel("SysMonitor")
        logo.setStyleSheet(
            "font-size: 19pt; font-weight: bold; "
            "color: #E5E7EB; padding: 0 8px;"
        )

        subtitle = QLabel("SYSTEM MONITOR")
        subtitle.setObjectName("SecondaryText")
        subtitle.setStyleSheet("font-size: 8pt; padding: 0 8px;")

        navigation_label = QLabel("NAVIGATION")
        navigation_label.setObjectName("SecondaryText")
        navigation_label.setStyleSheet(
            "font-size: 8pt; font-weight: bold; "
            "padding: 20px 8px 8px;"
        )

        layout.addWidget(logo)
        layout.addWidget(subtitle)
        layout.addWidget(navigation_label)

        for page_key, page_name in self._page_names.items():
            button = QPushButton(page_name)
            button.setObjectName("NavButton")
            button.setCursor(Qt.CursorShape.PointingHandCursor)
            button.setFixedHeight(42)

            button.clicked.connect(
                lambda checked=False, key=page_key: self._switch_page(key)
            )

            self._navigation_buttons[page_key] = button
            layout.addWidget(button)

        layout.addStretch()

        footer = QLabel("SysMonitor v0.1.0")
        footer.setObjectName("SecondaryText")
        footer.setStyleSheet("font-size: 8pt; padding: 8px;")

        layout.addWidget(footer)

        return sidebar

    def _create_content_area(self) -> QWidget:
        """Создаёт центральную область главного окна"""

        content = QWidget()
        content.setObjectName("ContentArea")

        layout = QVBoxLayout(content)
        layout.setContentsMargins(30, 26, 30, 26)
        layout.setSpacing(20)

        self._page_title = QLabel("Dashboard")
        self._page_title.setObjectName("PageTitle")

        self._page_subtitle = QLabel("System overview")
        self._page_subtitle.setObjectName("SecondaryText")

        header_layout = QVBoxLayout()
        header_layout.setSpacing(4)
        header_layout.addWidget(self._page_title)
        header_layout.addWidget(self._page_subtitle)

        self._stacked_widget = QStackedWidget()

        self._create_pages()

        layout.addLayout(header_layout)
        layout.addWidget(self._stacked_widget, stretch=1)

        return content

    def _create_pages(self) -> None:
        """Создаёт страницы приложения"""

        for page_key, page_name in self._page_names.items():
            page: QWidget

            if page_key == "dashboard":
                self._dashboard_page = DashboardPage()
                page = self._dashboard_page

            elif page_key == "cpu":
                self._cpu_page = CPUPage()
                page = self._cpu_page

            elif page_key == "gpu":
                self._gpu_page = GPUPage()
                page = self._gpu_page

            elif page_key == "ram":
                self._ram_page = RAMPage()
                page = self._ram_page

            elif page_key == "disks":
                self._disk_page = DiskPage()
                page = self._disk_page

            else:
                page = QWidget()

                page_layout = QVBoxLayout(page)
                page_layout.setAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )

                placeholder = QLabel(
                    f"{page_name}\n\n"
                    "This page is under development"
                )
                placeholder.setObjectName("SecondaryText")
                placeholder.setAlignment(
                    Qt.AlignmentFlag.AlignCenter
                )
                placeholder.setStyleSheet("font-size: 13pt;")

                page_layout.addWidget(placeholder)

            self._pages[page_key] = page
            self._stacked_widget.addWidget(page)

    def _switch_page(self, page_key: str) -> None:
        """Переключает текущую страницу"""

        page = self._pages[page_key]
        self._stacked_widget.setCurrentWidget(page)

        page_name = self._page_names[page_key]
        self._page_title.setText(page_name)

        self._page_subtitle.setText(
            "System overview"
            if page_key == "dashboard"
            else f"{page_name} monitoring"
        )

        for key, button in self._navigation_buttons.items():
            is_active = key == page_key
            button.setProperty("active", is_active)

            button.style().unpolish(button)
            button.style().polish(button)

    def _handle_monitoring_error(self, message: str) -> None:
        """Отображает ошибку мониторинга"""

        self._page_subtitle.setText(
            f"Monitoring error: {message}"
        )

    def closeEvent(self, event: QCloseEvent) -> None:
        """Асинхронно завершает приложение"""

        if self._is_closing:
            event.accept()
            return

        self._is_closing = True
        event.ignore()

        self.setEnabled(False)
        self._page_subtitle.setText("Stopping monitoring...")

        # Страховочный таймер на случай зависания коллектора
        QTimer.singleShot(3000, self._force_close)

        self._monitoring_controller.stop()

    def _on_monitoring_stopped(self) -> None:
        """Закрывает окно после завершения рабочего потока"""

        if not self._is_closing:
            return

        self.close()

    def _force_close(self) -> None:
        """Принудительно закрывает окно, если остановка затянулась"""

        if self._is_closing:
            self.close()

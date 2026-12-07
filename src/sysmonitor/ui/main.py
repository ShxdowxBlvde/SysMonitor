from PySide6.QtWidgets import QApplication

from sysmonitor.ui.main_window import MainWindow
from sysmonitor.ui.styles import get_stylesheet


def main() -> None:
    """Запускает графический интерфейс SysMonitor."""

    app = QApplication([])
    app.setApplicationName("SysMonitor")
    app.setStyleSheet(get_stylesheet())

    window = MainWindow()
    window.show()

    app.exec()


if __name__ == "__main__":
    main()
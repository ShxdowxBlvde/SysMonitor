import sys

from PySide6.QtWidgets import QApplication, QLabel, QMainWindow


def run() -> None:
    app = QApplication(sys.argv)
    window = QMainWindow()
    window.setWindowTitle("SysMonitor")
    window.resize(1000, 650)

    label = QLabel("SysMonitor is running")
    window.setCentralWidget(label)

    window.show()

    sys.exit(app.exec())

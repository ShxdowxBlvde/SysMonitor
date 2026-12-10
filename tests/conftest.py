
import pytest
from PySide6.QtCore import QCoreApplication


@pytest.fixture(scope="session")
def qt_app() -> QCoreApplication:
    """Создаёт Qt-приложение для тестов."""

    app = QCoreApplication.instance()

    if app is None:
        app = QCoreApplication([])

    return app

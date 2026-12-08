
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)


class MetricCard(QFrame):
    """Карточка для отображения системного показателя."""

    def __init__(
        self,
        title: str,
        unit: str = "%",
        subtitle: str = "",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)

        self._unit = unit

        self.setObjectName("MetricCard")

        self._setup_ui(title, subtitle)

    def _setup_ui(self, title: str, subtitle: str) -> None:
        """Создаёт структуру карточки."""

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)

        self._title_label = QLabel(title)
        self._title_label.setObjectName("MetricTitle")

        value_layout = QHBoxLayout()
        value_layout.setSpacing(5)

        self._value_label = QLabel("--")
        self._value_label.setObjectName("MetricValue")

        self._unit_label = QLabel(self._unit)
        self._unit_label.setObjectName("MetricUnit")

        value_layout.addWidget(self._value_label)
        value_layout.addWidget(self._unit_label)
        value_layout.addStretch()

        self._subtitle_label = QLabel(subtitle)
        self._subtitle_label.setObjectName("MetricSubtitle")

        layout.addWidget(self._title_label)
        layout.addLayout(value_layout)
        layout.addWidget(self._subtitle_label)

    def set_value(self, value: str | int | float) -> None:
        """Изменяет основное значение."""

        self._value_label.setText(str(value))

    def set_subtitle(self, subtitle: str) -> None:
        """Изменяет дополнительную информацию."""

        self._subtitle_label.setText(subtitle)

    def set_data(
        self,
        value: str | int | float,
        subtitle: str,
    ) -> None:
        """Обновляет значение и дополнительную информацию."""

        self.set_value(value)
        self.set_subtitle(subtitle)

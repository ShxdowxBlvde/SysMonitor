
import pyqtgraph as pg
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget

from sysmonitor.ui.styles import COLORS


class GraphWidget(QFrame):
    """Виджет графика для отображения истории системных показателей."""

    MAX_POINTS = 60

    def __init__(
        self,
        title: str,
        line_color: str | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)

        self._values: list[float] = []

        self.setObjectName("HardwareCard")

        self._setup_ui(title, line_color or COLORS["accent"])

    def _setup_ui(self, title: str, line_color: str) -> None:
        """Создаёт интерфейс графика."""

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        title_label = QLabel(title)
        title_label.setObjectName("SectionTitle")

        self._plot_widget = pg.PlotWidget(
            antialias=True,
        )
        self._plot_widget.setBackground(COLORS["surface"])
        self._plot_widget.setMinimumHeight(220)

        self._plot_widget.setLabel("left", "Usage", units="%")
        self._plot_widget.setLabel("bottom", "Samples")

        self._plot_widget.setYRange(0, 100, padding=0)
        self._plot_widget.showGrid(x=True, y=True, alpha=0.15)

        self._plot_widget.getAxis("left").setPen(
            COLORS["text_secondary"]
        )
        self._plot_widget.getAxis("bottom").setPen(
            COLORS["text_secondary"]
        )

        self._curve: pg.PlotDataItem = self._plot_widget.plot(
            pen=pg.mkPen(line_color, width=2)
        )

        layout.addWidget(title_label)
        layout.addWidget(self._plot_widget)

    def set_data(self, values: list[float]) -> None:
        """Полностью заменяет данные графика."""

        self._values = values[-self.MAX_POINTS:]
        self._update_curve()

    def add_value(self, value: float) -> None:
        """Добавляет новое значение на график."""

        self._values.append(value)

        if len(self._values) > self.MAX_POINTS:
            self._values.pop(0)

        self._update_curve()

    def _update_curve(self) -> None:
        """Обновляет линию графика."""

        x_values = list(range(len(self._values)))
        self._curve.setData(x_values, self._values)


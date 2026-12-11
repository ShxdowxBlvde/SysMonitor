
import pyqtgraph as pg

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QLabel,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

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
        self.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        self._setup_ui(title, line_color or COLORS["accent"])

    def _setup_ui(self, title: str, line_color: str) -> None:
        """Создаёт интерфейс графика."""

        layout = QVBoxLayout(self)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(10)

        title_label = QLabel(title)
        title_label.setObjectName("SectionTitle")

        self._plot_widget = pg.PlotWidget(antialias=True)
        self._plot_widget.setBackground(COLORS["surface"])
        self._plot_widget.setMinimumHeight(190)

        self._plot_widget.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        plot_item = self._plot_widget.getPlotItem()
        view_box = self._plot_widget.getViewBox()

        # Убираем кнопки Auto Range и контекстное меню.
        plot_item.hideButtons()
        plot_item.setMenuEnabled(False)
        view_box.setMenuEnabled(False)

        # Полностью отключаем взаимодействие мышью.
        view_box.setMouseEnabled(x=False, y=False)

        self._plot_widget.setContextMenuPolicy(
            Qt.ContextMenuPolicy.NoContextMenu
        )

        # Фиксированный диапазон осей.
        self._plot_widget.setXRange(
            0,
            self.MAX_POINTS - 1,
            padding=0,
        )
        self._plot_widget.setYRange(
            0,
            100,
            padding=0,
        )

        view_box.setLimits(
            xMin=0,
            xMax=self.MAX_POINTS - 1,
            yMin=0,
            yMax=100,
        )

        self._plot_widget.setLabel("left", "Usage", units="%")
        self._plot_widget.setLabel("bottom", "Samples")

        self._plot_widget.showGrid(
            x=True,
            y=True,
            alpha=0.15,
        )

        self._plot_widget.getAxis("left").setPen(
            COLORS["text_secondary"]
        )
        self._plot_widget.getAxis("bottom").setPen(
            COLORS["text_secondary"]
        )

        self._curve: pg.PlotDataItem = self._plot_widget.plot(
            pen=pg.mkPen(line_color, width=2),
        )

        self._curve.setClipToView(True)

        layout.addWidget(title_label)
        layout.addWidget(self._plot_widget, stretch=1)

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

        self._curve.setData(
            x_values,
            self._values,
        )

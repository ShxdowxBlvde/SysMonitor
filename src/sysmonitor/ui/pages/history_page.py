
from datetime import datetime, timedelta

import pyqtgraph as pg

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPushButton,
    QVBoxLayout,
    QWidget,
)
from pyqtgraph.graphicsItems.DateAxisItem import DateAxisItem

from sysmonitor.services.history_service import HistoryStatistics
from sysmonitor.ui.styles import COLORS


class HistoryPage(QWidget):
    """Страница просмотра истории системных показателей"""

    history_requested = Signal(object, object)
    clear_requested = Signal()

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self._records: list[dict] = []
        self._statistics: HistoryStatistics | None = None

        self._setup_ui()
        self._connect_signals()

    def _setup_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(18)

        toolbar = QHBoxLayout()
        toolbar.setSpacing(12)

        period_label = QLabel("Period")
        period_label.setObjectName("SecondaryText")

        self._period_combo = QComboBox()
        self._period_combo.addItem("Last hour", 1)
        self._period_combo.addItem("Last 6 hours", 6)
        self._period_combo.addItem("Last 24 hours", 24)
        self._period_combo.addItem("Last 7 days", 168)

        metric_label = QLabel("Metric")
        metric_label.setObjectName("SecondaryText")

        self._metric_combo = QComboBox()
        self._metric_combo.addItem("CPU", "cpu")
        self._metric_combo.addItem("RAM", "ram")
        self._metric_combo.addItem("GPU", "gpu")

        self._clear_button = QPushButton("Clear history")
        self._clear_button.setObjectName("DangerButton")
        self._clear_button.setCursor(
            Qt.CursorShape.PointingHandCursor
        )

        toolbar.addWidget(period_label)
        toolbar.addWidget(self._period_combo)
        toolbar.addSpacing(12)
        toolbar.addWidget(metric_label)
        toolbar.addWidget(self._metric_combo)
        toolbar.addStretch()
        toolbar.addWidget(self._clear_button)

        main_layout.addLayout(toolbar)

        self._status_label = QLabel("Loading history...")
        self._status_label.setObjectName("SecondaryText")
        main_layout.addWidget(self._status_label)

        statistics_layout = QHBoxLayout()
        statistics_layout.setSpacing(14)

        self._average_card, self._average_value = (
            self._create_stat_card("Average")
        )
        self._minimum_card, self._minimum_value = (
            self._create_stat_card("Minimum")
        )
        self._maximum_card, self._maximum_value = (
            self._create_stat_card("Maximum")
        )

        statistics_layout.addWidget(self._average_card)
        statistics_layout.addWidget(self._minimum_card)
        statistics_layout.addWidget(self._maximum_card)

        main_layout.addLayout(statistics_layout)

        chart_card = QFrame()
        chart_card.setObjectName("HardwareCard")

        chart_layout = QVBoxLayout(chart_card)
        chart_layout.setContentsMargins(18, 16, 18, 16)
        chart_layout.setSpacing(12)

        chart_title = QLabel("Performance history")
        chart_title.setObjectName("SectionTitle")

        self._plot_widget = pg.PlotWidget(
            axisItems={
                "bottom": DateAxisItem(orientation="bottom"),
            },
            antialias=True,
        )

        self._plot_widget.setBackground(COLORS["surface"])
        self._plot_widget.setMinimumHeight(300)

        plot_item = self._plot_widget.getPlotItem()
        plot_item.hideButtons()
        plot_item.setMenuEnabled(False)

        view_box = self._plot_widget.getViewBox()
        view_box.setMouseEnabled(x=True, y=False)
        view_box.setLimits(yMin=0, yMax=100)

        self._plot_widget.setYRange(0, 100, padding=0)
        self._plot_widget.setLabel("left", "Usage", units="%")
        self._plot_widget.setLabel("bottom", "Time")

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

        self._curve = self._plot_widget.plot(
            pen=pg.mkPen(COLORS["accent"], width=2),
            connect="finite",
        )

        chart_layout.addWidget(chart_title)
        chart_layout.addWidget(self._plot_widget)

        main_layout.addWidget(chart_card, stretch=1)

    def _create_stat_card(
        self,
        title: str,
    ) -> tuple[QFrame, QLabel]:
        """Создаёт карточку статистики"""

        card = QFrame()
        card.setObjectName("MetricCard")

        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 14, 16, 14)
        layout.setSpacing(8)

        title_label = QLabel(title)
        title_label.setObjectName("MetricTitle")

        value_label = QLabel("--")
        value_label.setObjectName("MetricValue")

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        return card, value_label

    def _connect_signals(self) -> None:
        self._period_combo.currentIndexChanged.connect(
            self._request_history
        )
        self._metric_combo.currentIndexChanged.connect(
            self._update_display
        )
        self._clear_button.clicked.connect(
            self._confirm_clear
        )

    def request_refresh(self) -> None:
        """Запрашивает обновление истории"""

        self._request_history()

    def _request_history(self) -> None:
        hours = self._period_combo.currentData()

        end = datetime.now()
        start = end - timedelta(hours=hours)

        self._status_label.setText("Loading history...")
        self.history_requested.emit(start, end)

    def set_history_data(
        self,
        records: list[dict],
        statistics: HistoryStatistics,
    ) -> None:
        """Принимает загруженные данные"""

        self._records = records
        self._statistics = statistics

        self._update_display()

        if not records:
            self._status_label.setText(
                "No history available for this period."
            )
        else:
            self._status_label.setText(
                f"Loaded {len(records):,} measurements."
            )

    def _update_display(self) -> None:
        """Обновляет график и статистические карточки"""

        metric = self._metric_combo.currentData()

        if metric == "cpu":
            values = [
                record["cpu_usage"]
                for record in self._records
            ]
            statistics = (
                self._statistics.cpu_usage
                if self._statistics else None
            )
            color = COLORS["accent"]

        elif metric == "ram":
            values = [
                (
                    record["ram_used"] / record["ram_total"] * 100
                    if record["ram_total"] > 0
                    else float("nan")
                )
                for record in self._records
            ]
            statistics = (
                self._statistics.ram_usage
                if self._statistics else None
            )
            color = "#4DA3FF"

        else:
            values = [
                (
                    record["gpu_usage"]
                    if record["gpu_usage"] is not None
                    else float("nan")
                )
                for record in self._records
            ]
            statistics = (
                self._statistics.gpu_usage
                if self._statistics else None
            )
            color = "#A78BFA"

        timestamps = [
            record["timestamp"]
            for record in self._records
        ]

        self._curve.setPen(pg.mkPen(color, width=2))
        self._curve.setData(timestamps, values)

        self._update_statistics(statistics)

        if metric == "gpu" and not any(
            record["gpu_usage"] is not None
            for record in self._records
        ):
            self._status_label.setText(
                "GPU data is unavailable for this period"
            )

    def _update_statistics(self, statistics) -> None:
        """Обновляет статистические карточки"""

        if statistics is None:
            self._average_value.setText("--")
            self._minimum_value.setText("--")
            self._maximum_value.setText("--")
            return

        self._average_value.setText(
            f"{statistics.average:.1f}%"
        )
        self._minimum_value.setText(
            f"{statistics.minimum:.1f}%"
        )
        self._maximum_value.setText(
            f"{statistics.maximum:.1f}%"
        )

    def _confirm_clear(self) -> None:
        """Запрашивает подтверждение очистки"""

        result = QMessageBox.question(
            self,
            "Clear history",
            "Are you sure you want to delete all saved history?",
            QMessageBox.StandardButton.Yes
            | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )

        if result == QMessageBox.StandardButton.Yes:
            self._clear_button.setEnabled(False)
            self._clear_button.setText("Clearing...")
            self.clear_requested.emit()

    def set_clear_result(self, deleted_count: int) -> None:
        """Обрабатывает результат очистки"""

        self._clear_button.setEnabled(True)
        self._clear_button.setText("Clear history")

        self._records = []
        self._statistics = None
        self._curve.clear()

        self._update_statistics(None)

        self._status_label.setText(
            f"History cleared. Deleted {deleted_count:,} records."
        )

    def set_error(self, message: str) -> None:
        """Отображает ошибку истории"""

        self._status_label.setText(message)
        self._clear_button.setEnabled(True)
        self._clear_button.setText("Clear history")

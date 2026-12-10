
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QVBoxLayout,
    QWidget,
)

from sysmonitor.core.models import SystemSnapshot
from sysmonitor.ui.styles import COLORS
from sysmonitor.ui.widgets.graph_widget import GraphWidget
from sysmonitor.ui.widgets.metric_card import MetricCard


class CPUPage(QWidget):
    """Страница подробного мониторинга процессора."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self.cpu_card: MetricCard
        self.frequency_card: MetricCard

        self.cpu_graph: GraphWidget

        self._specs_label: QLabel
        self._cores_layout: QGridLayout
        self._core_widgets: list[tuple[QLabel, QProgressBar]] = []

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Создаёт интерфейс страницы CPU."""

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 10, 0, 0)
        main_layout.setSpacing(18)

        # Карточки основных показателей
        metrics_layout = QHBoxLayout()
        metrics_layout.setSpacing(15)

        self.cpu_card = MetricCard(
            title="CPU Usage",
            unit="%",
            subtitle="Total processor load",
        )

        self.frequency_card = MetricCard(
            title="Current Frequency",
            unit="MHz",
            subtitle="Current processor frequency",
        )

        metrics_layout.addWidget(self.cpu_card)
        metrics_layout.addWidget(self.frequency_card)

        main_layout.addLayout(metrics_layout)

        # График загрузки процессора
        self.cpu_graph = GraphWidget(
            title="CPU PERFORMANCE",
            line_color=COLORS["accent"],
        )

        main_layout.addWidget(self.cpu_graph, stretch=2)

        # Информация о процессоре и ядрах
        details_layout = QHBoxLayout()
        details_layout.setSpacing(15)

        specs_panel = self._create_panel("PROCESSOR INFORMATION")
        specs_layout = specs_panel.layout()

        self._specs_label = QLabel("Waiting for data...")
        self._specs_label.setObjectName("SecondaryText")
        self._specs_label.setWordWrap(True)

        specs_layout.addWidget(self._specs_label)
        specs_layout.addStretch()

        cores_panel = self._create_panel("LOGICAL CORE USAGE")
        self._cores_layout = QGridLayout()
        self._cores_layout.setSpacing(12)

        cores_panel.layout().addLayout(self._cores_layout)

        details_layout.addWidget(specs_panel, stretch=1)
        details_layout.addWidget(cores_panel, stretch=2)

        main_layout.addLayout(details_layout, stretch=2)

    @staticmethod
    def _create_panel(title: str) -> QFrame:
        """Создаёт панель с заголовком."""

        panel = QFrame()
        panel.setObjectName("HardwareCard")
        panel.setMinimumHeight(160)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        title_label = QLabel(title)
        title_label.setObjectName("SectionTitle")

        layout.addWidget(title_label)

        return panel

    def update_snapshot(self, snapshot: SystemSnapshot) -> None:
        """Обновляет страницу данными снимка системы."""

        self._update_metrics(snapshot)
        self._update_graph(snapshot)
        self._update_specs(snapshot)
        self._update_cores(snapshot)

    def _update_metrics(self, snapshot: SystemSnapshot) -> None:
        """Обновляет карточки показателей."""

        cpu = snapshot.cpu

        self.cpu_card.set_data(
            f"{cpu.cpu_usage:.1f}",
            "Total processor load",
        )

        if cpu.current_frequency is None:
            self.frequency_card.set_data(
                "--",
                "Frequency unavailable",
            )
        else:
            self.frequency_card.set_data(
                f"{cpu.current_frequency:.0f}",
                "Current processor frequency",
            )

    def _update_graph(self, snapshot: SystemSnapshot) -> None:
        """Обновляет график общей загрузки CPU."""

        self.cpu_graph.add_value(snapshot.cpu.cpu_usage)

    def _update_specs(self, snapshot: SystemSnapshot) -> None:
        """Обновляет статические характеристики процессора."""

        cpu = snapshot.cpu_static

        physical_cores = (
            str(cpu.physical_cores)
            if cpu.physical_cores is not None
            else "Unknown"
        )

        logical_cores = (
            str(cpu.logical_cores)
            if cpu.logical_cores is not None
            else "Unknown"
        )

        min_frequency = (
            f"{cpu.min_frequency:.0f} MHz"
            if cpu.min_frequency is not None
            else "Unknown"
        )

        max_frequency = (
            f"{cpu.max_frequency:.0f} MHz"
            if cpu.max_frequency is not None
            else "Unknown"
        )

        l3_cache = (
            f"{cpu.l3_cache / (1024 ** 2):.1f} MB"
            if cpu.l3_cache is not None
            else "Unknown"
        )

        self._specs_label.setText(
            f"Processor: {cpu.name}\n"
            f"Physical cores: {physical_cores}\n"
            f"Logical cores: {logical_cores}\n"
            f"Minimum frequency: {min_frequency}\n"
            f"Maximum frequency: {max_frequency}\n"
            f"L3 cache: {l3_cache}"
        )

    def _update_cores(self, snapshot: SystemSnapshot) -> None:
        """Обновляет показатели отдельных логических ядер."""

        core_usages = snapshot.cpu.core_usages

        if not core_usages:
            self._clear_core_widgets()

            label = QLabel("Per-core data unavailable")
            label.setObjectName("SecondaryText")
            self._cores_layout.addWidget(label, 0, 0)

            self._core_widgets = []
            return

        if len(core_usages) != len(self._core_widgets):
            self._create_core_widgets(len(core_usages))

        for index, usage in enumerate(core_usages):
            label, progress_bar = self._core_widgets[index]

            label.setText(f"Core {index + 1}: {usage:.1f}%")
            progress_bar.setValue(round(max(0.0, min(usage, 100.0))))

    def _clear_core_widgets(self) -> None:
        """Удаляет старые виджеты загрузки ядер."""

        while self._cores_layout.count():
            item = self._cores_layout.takeAt(0)

            widget = item.widget()
            if widget is not None:
                widget.deleteLater()

        self._core_widgets = []

    def _create_core_widgets(self, core_count: int) -> None:
        """Создаёт виджеты для каждого логического ядра."""

        self._clear_core_widgets()

        for index in range(core_count):
            core_container = QWidget()
            core_layout = QVBoxLayout(core_container)
            core_layout.setContentsMargins(0, 0, 0, 0)
            core_layout.setSpacing(4)

            label = QLabel(f"Core {index + 1}: --")
            label.setObjectName("SecondaryText")

            progress_bar = QProgressBar()
            progress_bar.setRange(0, 100)
            progress_bar.setValue(0)
            progress_bar.setTextVisible(False)
            progress_bar.setFixedHeight(8)

            core_layout.addWidget(label)
            core_layout.addWidget(progress_bar)

            column = index % 2
            row = index // 2

            self._cores_layout.addWidget(
                core_container,
                row,
                column,
            )

            self._core_widgets.append((label, progress_bar))

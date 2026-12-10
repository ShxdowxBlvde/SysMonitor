
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from sysmonitor.core.models import SystemSnapshot
from sysmonitor.ui.styles import COLORS
from sysmonitor.ui.widgets.graph_widget import GraphWidget


class CPUPage(QWidget):
    """Страница мониторинга процессора."""

    def __init__(self) -> None:
        super().__init__()

        self.setObjectName("CPUPage")
        self.setMinimumWidth(0)

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Создаёт основную структуру страницы."""

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        self._scroll_area = QScrollArea()
        self._scroll_area.setWidgetResizable(True)
        self._scroll_area.setFrameShape(QFrame.Shape.NoFrame)

        self._scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )
        self._scroll_area.setVerticalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAsNeeded
        )

        background = COLORS["background"]

        self._scroll_area.setStyleSheet(
            f"""
            QScrollArea {{
                background-color: {background};
                border: none;
            }}

            QScrollArea QWidget#CPUPageContent {{
                background-color: {background};
            }}

            QScrollBar:vertical {{
                background-color: {background};
                width: 8px;
                margin: 0;
                border: none;
            }}

            QScrollBar::handle:vertical {{
                background-color: {COLORS["border_hover"]};
                min-height: 30px;
                border-radius: 4px;
            }}

            QScrollBar::handle:vertical:hover {{
                background-color: {COLORS["text_secondary"]};
            }}

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {{
                height: 0;
                border: none;
            }}

            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical {{
                background-color: {background};
            }}
            """
        )

        self._scroll_area.viewport().setStyleSheet(
            f"background-color: {background};"
        )

        content = QWidget()
        content.setMinimumWidth(0)
        content.setObjectName("CPUPageContent")

        content.setStyleSheet(
            f"QWidget#CPUPageContent {{ background-color: {background}; }}"
        )

        main_layout = QVBoxLayout(content)
        main_layout.setContentsMargins(0, 0, 0, 8)
        main_layout.setSpacing(14)

        self._create_overview(main_layout)
        self._create_metrics(main_layout)
        self._create_graph(main_layout)
        self._create_specifications(main_layout)

        main_layout.addStretch()

        self._scroll_area.setWidget(content)
        outer_layout.addWidget(self._scroll_area)

    def _create_overview(self, parent_layout: QVBoxLayout) -> None:
        """Создаёт блок общей информации о процессоре."""

        card = self._create_card()
        card.setMinimumHeight(120)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        header = QHBoxLayout()

        title = QLabel("PROCESSOR OVERVIEW")
        title.setObjectName("SectionTitle")

        self._status_label = QLabel("Monitoring")
        self._status_label.setObjectName("SecondaryText")

        header.addWidget(title)
        header.addStretch()
        header.addWidget(self._status_label)

        layout.addLayout(header)

        content = QHBoxLayout()
        content.setSpacing(20)

        usage_layout = QVBoxLayout()
        usage_layout.setSpacing(2)

        self._usage_value = QLabel("—")
        self._usage_value.setObjectName("CPUOverviewValue")

        usage_caption = QLabel("Overall CPU utilization")
        usage_caption.setObjectName("SecondaryText")

        usage_layout.addWidget(self._usage_value)
        usage_layout.addWidget(usage_caption)

        self._processor_name = QLabel(
            "Processor information unavailable"
        )
        self._processor_name.setObjectName("CPUProcessorName")
        self._processor_name.setWordWrap(True)
        self._processor_name.setMinimumWidth(0)
        self._processor_name.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignVCenter
        )
        self._processor_name.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        content.addLayout(usage_layout)
        content.addStretch()
        content.addWidget(self._processor_name, stretch=1)

        layout.addLayout(content)

        parent_layout.addWidget(card)

    def _create_metrics(self, parent_layout: QVBoxLayout) -> None:
        """Создаёт карточки основных характеристик CPU."""

        metrics_layout = QGridLayout()
        metrics_layout.setSpacing(10)

        self._physical_cores_value = self._create_metric_card(
            metrics_layout,
            "PHYSICAL CORES",
            0,
            0,
        )

        self._logical_cores_value = self._create_metric_card(
            metrics_layout,
            "LOGICAL CORES",
            0,
            1,
        )

        self._min_frequency_value = self._create_metric_card(
            metrics_layout,
            "MIN FREQUENCY",
            1,
            0,
        )

        self._max_frequency_value = self._create_metric_card(
            metrics_layout,
            "MAX FREQUENCY",
            1,
            1,
        )

        metrics_layout.setColumnStretch(0, 1)
        metrics_layout.setColumnStretch(1, 1)

        parent_layout.addLayout(metrics_layout)

    def _create_metric_card(
        self,
        grid: QGridLayout,
        title: str,
        row: int,
        column: int,
    ) -> QLabel:
        """Создаёт отдельную карточку характеристики."""

        card = self._create_card()
        card.setMinimumHeight(82)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(16, 12, 16, 12)
        layout.setSpacing(6)

        title_label = QLabel(title)
        title_label.setObjectName("MetricTitle")
        title_label.setWordWrap(True)

        value_label = QLabel("—")
        value_label.setObjectName("MetricValue")
        value_label.setWordWrap(True)
        value_label.setMinimumWidth(0)

        layout.addWidget(title_label)
        layout.addWidget(value_label)

        grid.addWidget(card, row, column)

        return value_label

    def _create_graph(self, parent_layout: QVBoxLayout) -> None:
        """Создаёт график загрузки процессора."""

        graph_card = self._create_card()
        graph_card.setMinimumHeight(270)
        graph_card.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        layout = QVBoxLayout(graph_card)
        layout.setContentsMargins(12, 12, 12, 12)

        self._cpu_graph = GraphWidget("CPU UTILIZATION HISTORY")

        layout.addWidget(self._cpu_graph, stretch=1)

        parent_layout.addWidget(graph_card, stretch=1)

    def _create_specifications(
        self,
        parent_layout: QVBoxLayout,
    ) -> None:
        """Создаёт блок дополнительных характеристик процессора."""

        card = self._create_card()

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 14, 20, 14)
        layout.setSpacing(10)

        title = QLabel("PROCESSOR SPECIFICATIONS")
        title.setObjectName("SectionTitle")

        layout.addWidget(title)

        self._model_value = self._add_specification_row(
            layout,
            "Processor model",
        )

        self._l3_cache_value = self._add_specification_row(
            layout,
            "L3 Cache",
        )

        parent_layout.addWidget(card)

    def _add_specification_row(
        self,
        layout: QVBoxLayout,
        title: str,
    ) -> QLabel:
        """Добавляет строку характеристики."""

        row = QHBoxLayout()
        row.setSpacing(12)

        title_label = QLabel(title)
        title_label.setObjectName("SecondaryText")

        value_label = QLabel("—")
        value_label.setObjectName("SpecificationValue")
        value_label.setWordWrap(True)
        value_label.setMinimumWidth(0)
        value_label.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignVCenter
        )

        row.addWidget(title_label)
        row.addStretch()
        row.addWidget(value_label)

        layout.addLayout(row)

        return value_label

    @staticmethod
    def _create_card() -> QFrame:
        """Создаёт стандартную карточку страницы."""

        card = QFrame()
        card.setObjectName("HardwareCard")
        card.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )
        return card

    @staticmethod
    def _format_frequency(value: float | None) -> str:
        """Преобразует частоту из MHz в GHz."""

        if value is None or value <= 0:
            return "Not reported"

        return f"{value / 1000:.2f} GHz"

    @staticmethod
    def _format_cache(value: int | None) -> str:
        """Преобразует размер кэша из байтов в MB."""

        if value is None or value <= 0:
            return "Not reported"

        return f"{value / (1024 ** 2):.0f} MB"

    def update_snapshot(self, snapshot: SystemSnapshot) -> None:
        """Обновляет данные страницы."""

        cpu = snapshot.cpu
        cpu_static = snapshot.cpu_static

        self._usage_value.setText(f"{cpu.cpu_usage:.1f}%")

        processor_name = cpu_static.name or "Unknown processor"

        self._processor_name.setText(processor_name)
        self._model_value.setText(processor_name)

        self._physical_cores_value.setText(
            str(cpu_static.physical_cores)
            if cpu_static.physical_cores is not None
            else "Not reported"
        )

        self._logical_cores_value.setText(
            str(cpu_static.logical_cores)
            if cpu_static.logical_cores is not None
            else "Not reported"
        )

        self._min_frequency_value.setText(
            self._format_frequency(cpu_static.min_frequency)
        )

        self._max_frequency_value.setText(
            self._format_frequency(cpu_static.max_frequency)
        )

        self._l3_cache_value.setText(
            self._format_cache(cpu_static.l3_cache)
        )

        self._cpu_graph.add_value(cpu.cpu_usage)

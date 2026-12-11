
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

from sysmonitor.core.models import GPUInfo, SystemSnapshot
from sysmonitor.ui.styles import COLORS
from sysmonitor.ui.widgets.graph_widget import GraphWidget


class GPUPage(QWidget):
    """Страница мониторинга видеокарты."""

    def __init__(self) -> None:
        super().__init__()

        self.setObjectName("GPUPage")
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

            QScrollArea QWidget#GPUPageContent {{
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
        content.setObjectName("GPUPageContent")

        content.setStyleSheet(
            f"QWidget#GPUPageContent {{ background-color: {background}; }}"
        )

        main_layout = QVBoxLayout(content)
        main_layout.setContentsMargins(0, 0, 0, 8)
        main_layout.setSpacing(14)

        self._create_overview(main_layout)
        self._create_metrics(main_layout)
        self._create_graphs(main_layout)

        main_layout.addStretch()

        self._scroll_area.setWidget(content)
        outer_layout.addWidget(self._scroll_area)

    def _create_overview(
        self,
        parent_layout: QVBoxLayout,
    ) -> None:
        """Создаёт блок общей информации о видеокарте."""

        card = self._create_card()
        card.setMinimumHeight(120)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        header = QHBoxLayout()

        title = QLabel("GPU OVERVIEW")
        title.setObjectName("SectionTitle")

        self._status_label = QLabel("Waiting for data...")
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
        self._usage_value.setStyleSheet(
            f"""
            color: {COLORS["accent"]};
            font-size: 34px;
            font-weight: 700;
            """
        )

        usage_caption = QLabel("GPU utilization")
        usage_caption.setObjectName("SecondaryText")

        usage_layout.addWidget(self._usage_value)
        usage_layout.addWidget(usage_caption)

        self._gpu_name = QLabel(
            "Graphics card information unavailable"
        )
        self._gpu_name.setObjectName("SpecificationValue")
        self._gpu_name.setWordWrap(True)
        self._gpu_name.setMinimumWidth(0)
        self._gpu_name.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )
        self._gpu_name.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignVCenter
        )

        content.addLayout(usage_layout)
        content.addStretch()
        content.addWidget(self._gpu_name, stretch=1)

        layout.addLayout(content)

        parent_layout.addWidget(card)

    def _create_metrics(
        self,
        parent_layout: QVBoxLayout,
    ) -> None:
        """Создаёт карточки характеристик видеопамяти."""

        metrics_layout = QGridLayout()
        metrics_layout.setSpacing(10)

        self._vram_used_value = self._create_metric_card(
            metrics_layout,
            "VRAM USED",
            0,
            0,
        )

        self._vram_total_value = self._create_metric_card(
            metrics_layout,
            "TOTAL VRAM",
            0,
            1,
        )

        self._vram_free_value = self._create_metric_card(
            metrics_layout,
            "FREE VRAM",
            1,
            0,
        )

        self._vram_usage_value = self._create_metric_card(
            metrics_layout,
            "VRAM USAGE",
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
        card.setMinimumHeight(85)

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

    def _create_graphs(
        self,
        parent_layout: QVBoxLayout,
    ) -> None:
        """Создаёт графики загрузки GPU и видеопамяти."""

        graphs_layout = QGridLayout()
        graphs_layout.setSpacing(10)

        self._gpu_graph = GraphWidget(
            title="GPU UTILIZATION HISTORY",
            line_color=COLORS["accent"],
        )

        self._vram_graph = GraphWidget(
            title="VRAM UTILIZATION HISTORY",
            line_color=COLORS["success"],
        )

        self._gpu_graph.setMinimumHeight(250)
        self._vram_graph.setMinimumHeight(250)

        graphs_layout.addWidget(self._gpu_graph, 0, 0)
        graphs_layout.addWidget(self._vram_graph, 0, 1)

        graphs_layout.setColumnStretch(0, 1)
        graphs_layout.setColumnStretch(1, 1)

        parent_layout.addLayout(graphs_layout)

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
    def _format_vram(value: int) -> str:
        """Преобразует объём VRAM из MB в GB."""

        if value < 0:
            return "Not reported"

        return f"{value / 1024:.1f} GB"

    @staticmethod
    def _calculate_vram_usage(
        vram_used: int,
        vram_total: int,
    ) -> float:
        """Вычисляет процент использования видеопамяти."""

        if vram_total <= 0:
            return 0.0

        usage = vram_used / vram_total * 100

        return max(0.0, min(usage, 100.0))

    def _reset_gpu_data(self) -> None:
        """Сбрасывает показатели, если GPU недоступна."""

        self._status_label.setText("GPU unavailable")

        self._gpu_name.setText(
            "Graphics card information unavailable"
        )

        self._usage_value.setText("—")

        self._vram_used_value.setText("Not available")
        self._vram_total_value.setText("Not available")
        self._vram_free_value.setText("Not available")
        self._vram_usage_value.setText("Not available")

        self._gpu_graph.set_data([])
        self._vram_graph.set_data([])

    def _update_gpu(self, gpu: GPUInfo) -> None:
        """Обновляет показатели видеокарты."""

        self._status_label.setText("Monitoring")

        self._gpu_name.setText(
            gpu.name or "Unknown graphics card"
        )

        gpu_usage = max(
            0.0,
            min(gpu.gpu_usage, 100.0),
        )

        self._usage_value.setText(f"{gpu_usage:.1f}%")

        self._gpu_graph.add_value(gpu_usage)

        self._vram_used_value.setText(
            self._format_vram(gpu.vram_used)
        )

        if gpu.vram_total <= 0:
            self._vram_total_value.setText("Not reported")
            self._vram_free_value.setText("Not reported")
            self._vram_usage_value.setText("Not reported")

            self._vram_graph.set_data([])
            return

        vram_free = max(
            0,
            gpu.vram_total - gpu.vram_used,
        )

        vram_usage = self._calculate_vram_usage(
            gpu.vram_used,
            gpu.vram_total,
        )

        self._vram_total_value.setText(
            self._format_vram(gpu.vram_total)
        )

        self._vram_free_value.setText(
            self._format_vram(vram_free)
        )

        self._vram_usage_value.setText(
            f"{vram_usage:.1f}%"
        )

        self._vram_graph.add_value(vram_usage)

    def update_snapshot(
        self,
        snapshot: SystemSnapshot,
    ) -> None:
        """Обновляет страницу данными системного снимка."""

        gpu = snapshot.gpu

        if gpu is None:
            self._reset_gpu_data()
            return

        self._update_gpu(gpu)

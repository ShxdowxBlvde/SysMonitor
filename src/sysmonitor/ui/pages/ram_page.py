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

from sysmonitor.core.models import RAMModuleInfo, SystemSnapshot
from sysmonitor.ui.styles import COLORS
from sysmonitor.ui.widgets.graph_widget import GraphWidget


class RAMPage(QWidget):
    """Страница мониторинга оперативной памяти."""

    def __init__(self) -> None:
        super().__init__()

        self.setObjectName("RAMPage")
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

            QScrollArea QWidget#RAMPageContent {{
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
        content.setObjectName("RAMPageContent")
        content.setStyleSheet(
            f"QWidget#RAMPageContent {{ background-color: {background}; }}"
        )

        main_layout = QVBoxLayout(content)
        main_layout.setContentsMargins(0, 0, 0, 8)
        main_layout.setSpacing(14)

        self._create_overview(main_layout)
        self._create_metrics(main_layout)
        self._create_graph(main_layout)
        self._create_modules_section(main_layout)

        main_layout.addStretch()

        self._scroll_area.setWidget(content)
        outer_layout.addWidget(self._scroll_area)

    def _create_overview(self, parent_layout: QVBoxLayout) -> None:
        """Создаёт блок общей информации об оперативной памяти."""

        card = self._create_card()
        card.setMinimumHeight(120)

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(12)

        header = QHBoxLayout()

        title = QLabel("MEMORY OVERVIEW")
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

        self._usage_caption = QLabel("Memory utilization")
        self._usage_caption.setObjectName("SecondaryText")

        usage_layout.addWidget(self._usage_value)
        usage_layout.addWidget(self._usage_caption)

        self._usage_details = QLabel("— used of —")
        self._usage_details.setObjectName("SecondaryText")
        self._usage_details.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignVCenter
        )
        self._usage_details.setWordWrap(True)
        self._usage_details.setMinimumWidth(0)
        self._usage_details.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        content.addLayout(usage_layout)
        content.addStretch()
        content.addWidget(self._usage_details, stretch=1)

        layout.addLayout(content)
        parent_layout.addWidget(card)

    def _create_metrics(self, parent_layout: QVBoxLayout) -> None:
        """Создаёт карточки основных характеристик RAM."""

        metrics_layout = QGridLayout()
        metrics_layout.setSpacing(10)

        self._total_capacity_value = self._create_metric_card(
            metrics_layout,
            "INSTALLED CAPACITY",
            0,
            0,
        )

        self._modules_count_value = self._create_metric_card(
            metrics_layout,
            "MEMORY MODULES",
            0,
            1,
        )

        self._frequency_value = self._create_metric_card(
            metrics_layout,
            "MEMORY FREQUENCY",
            0,
            2,
        )

        for column in range(3):
            metrics_layout.setColumnStretch(column, 1)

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
        """Создаёт график использования оперативной памяти."""

        graph_card = self._create_card()
        graph_card.setMinimumHeight(270)
        graph_card.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Expanding,
        )

        layout = QVBoxLayout(graph_card)
        layout.setContentsMargins(12, 12, 12, 12)

        self._ram_graph = GraphWidget("MEMORY UTILIZATION HISTORY")

        layout.addWidget(self._ram_graph, stretch=1)
        parent_layout.addWidget(graph_card, stretch=1)

    def _create_modules_section(
        self,
        parent_layout: QVBoxLayout,
    ) -> None:
        """Создаёт блок характеристик установленных модулей RAM."""

        card = self._create_card()

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 14, 20, 14)
        layout.setSpacing(10)

        title = QLabel("MEMORY MODULES")
        title.setObjectName("SectionTitle")

        layout.addWidget(title)

        self._modules_layout = QVBoxLayout()
        self._modules_layout.setSpacing(8)

        self._modules_placeholder = QLabel(
            "Memory module information unavailable"
        )
        self._modules_placeholder.setObjectName("SecondaryText")
        self._modules_placeholder.setWordWrap(True)

        self._modules_layout.addWidget(self._modules_placeholder)
        layout.addLayout(self._modules_layout)

        parent_layout.addWidget(card)

    def _add_module_row(
        self,
        layout: QVBoxLayout,
        index: int,
        module: RAMModuleInfo,
    ) -> None:
        """Добавляет строку с характеристиками одного модуля RAM."""

        row = QHBoxLayout()
        row.setSpacing(12)

        module_label = QLabel(f"Module {index}")
        module_label.setObjectName("SecondaryText")

        capacity_label = QLabel(
            self._format_capacity(module.capacity)
        )
        capacity_label.setObjectName("SpecificationValue")
        capacity_label.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignVCenter
        )

        frequency = self._get_module_frequency(module)
        frequency_label = QLabel(frequency)
        frequency_label.setObjectName("SecondaryText")
        frequency_label.setAlignment(
            Qt.AlignmentFlag.AlignRight
            | Qt.AlignmentFlag.AlignVCenter
        )

        row.addWidget(module_label)
        row.addStretch()
        row.addWidget(capacity_label)
        row.addWidget(frequency_label)

        layout.addLayout(row)

    def _clear_modules(self) -> None:
        """Удаляет предыдущие строки модулей."""

        while self._modules_layout.count():
            item = self._modules_layout.takeAt(0)
            widget = item.widget()

            if widget is not None:
                widget.deleteLater()

            child_layout = item.layout()
            if child_layout is not None:
                while child_layout.count():
                    child_item = child_layout.takeAt(0)
                    child_widget = child_item.widget()

                    if child_widget is not None:
                        child_widget.deleteLater()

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
    def _format_capacity(value: int | None) -> str:
        """Преобразует объём памяти из байтов в GB."""

        if value is None or value <= 0:
            return "Not reported"

        return f"{value / (1024 ** 3):.1f} GB"

    @staticmethod
    def _format_runtime_capacity(value: int | None) -> str:
        """Преобразует объём используемой RAM из MB в GB."""

        if value is None or value <= 0:
            return "Not reported"

        return f"{value / 1024:.1f} GB"

    @staticmethod
    def _get_module_frequency(module: RAMModuleInfo) -> str:
        """Возвращает наиболее актуальную доступную частоту модуля."""

        frequency = module.configured_speed or module.speed

        if frequency is None or frequency <= 0:
            return "Not reported"

        return f"{frequency} MHz"

    @staticmethod
    def _get_memory_frequency(modules: list[RAMModuleInfo]) -> str:
        """Определяет общую частоту установленных модулей."""

        frequencies = {
            module.configured_speed or module.speed
            for module in modules
            if (module.configured_speed or module.speed) is not None
            and (module.configured_speed or module.speed) > 0
        }

        if not frequencies:
            return "Not reported"

        if len(frequencies) > 1:
            return "Mixed"

        return f"{frequencies.pop()} MHz"

    @staticmethod
    def _calculate_usage(ram_used: int, ram_total: int) -> float:
        """Вычисляет процент использования оперативной памяти."""

        if ram_total <= 0:
            return 0.0

        return max(0.0, min(ram_used / ram_total * 100, 100.0))

    def update_snapshot(self, snapshot: SystemSnapshot) -> None:
        """Обновляет данные страницы."""

        ram = snapshot.ram
        modules = snapshot.ram_static.modules

        usage = self._calculate_usage(
            ram.ram_used,
            ram.ram_total,
        )

        # ram_used и ram_total приходят из RAMCollector в MB.
        # Для них используем отдельное преобразование, не затрагивая
        # capacity модулей, которое хранится в байтах.
        used = self._format_runtime_capacity(ram.ram_used)
        total = self._format_runtime_capacity(ram.ram_total)

        self._usage_value.setText(f"{usage:.1f}%")
        self._usage_details.setText(f"{used} used of {total}")

        installed_capacity = sum(
            module.capacity
            for module in modules
            if module.capacity > 0
        )

        self._total_capacity_value.setText(
            self._format_capacity(installed_capacity)
            if installed_capacity > 0
            else "Not reported"
        )

        self._modules_count_value.setText(str(len(modules)))
        self._frequency_value.setText(
            self._get_memory_frequency(modules)
        )

        self._clear_modules()

        if not modules:
            self._modules_placeholder = QLabel(
                "Memory module information unavailable"
            )
            self._modules_placeholder.setObjectName("SecondaryText")
            self._modules_placeholder.setWordWrap(True)
            self._modules_layout.addWidget(self._modules_placeholder)
        else:
            for index, module in enumerate(modules, start=1):
                self._add_module_row(
                    self._modules_layout,
                    index,
                    module,
                )

        self._ram_graph.add_value(usage)
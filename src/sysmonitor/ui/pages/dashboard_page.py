
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QVBoxLayout,
    QWidget,
)

from sysmonitor.core.models import SystemSnapshot
from sysmonitor.ui.styles import COLORS
from sysmonitor.ui.widgets.graph_widget import GraphWidget
from sysmonitor.ui.widgets.metric_card import MetricCard


class DashboardPage(QWidget):
    """Главная страница мониторинга системы."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self.cpu_card: MetricCard
        self.ram_card: MetricCard
        self.gpu_card: MetricCard
        self.vram_card: MetricCard

        self.cpu_graph: GraphWidget
        self.gpu_graph: GraphWidget

        self._cpu_info_label: QLabel
        self._gpu_info_label: QLabel
        self._disk_info_label: QLabel

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Создаёт интерфейс главной страницы."""

        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 10, 0, 0)
        main_layout.setSpacing(20)

        # Карточки показателей
        metrics_layout = QGridLayout()
        metrics_layout.setSpacing(15)

        self.cpu_card = MetricCard(
            title="CPU Usage",
            unit="%",
            subtitle="Processor load",
        )
        self.ram_card = MetricCard(
            title="RAM Usage",
            unit="GB",
            subtitle="Memory consumption",
        )
        self.gpu_card = MetricCard(
            title="GPU Usage",
            unit="%",
            subtitle="Graphics load",
        )
        self.vram_card = MetricCard(
            title="VRAM Usage",
            unit="GB",
            subtitle="Video memory",
        )

        metrics_layout.addWidget(self.cpu_card, 0, 0)
        metrics_layout.addWidget(self.ram_card, 0, 1)
        metrics_layout.addWidget(self.gpu_card, 0, 2)
        metrics_layout.addWidget(self.vram_card, 0, 3)

        main_layout.addLayout(metrics_layout)

        # Графики
        graphs_layout = QHBoxLayout()
        graphs_layout.setSpacing(15)

        self.cpu_graph = GraphWidget(
            title="CPU PERFORMANCE",
            line_color=COLORS["accent"],
        )
        self.gpu_graph = GraphWidget(
            title="GPU PERFORMANCE",
            line_color=COLORS["success"],
        )

        graphs_layout.addWidget(self.cpu_graph)
        graphs_layout.addWidget(self.gpu_graph)

        main_layout.addLayout(graphs_layout, stretch=2)

        # Информация об оборудовании
        hardware_layout = QGridLayout()
        hardware_layout.setSpacing(15)

        cpu_panel, self._cpu_info_label = self._create_info_panel(
            "PROCESSOR"
        )
        gpu_panel, self._gpu_info_label = self._create_info_panel(
            "GRAPHICS CARD"
        )
        disk_panel, self._disk_info_label = self._create_info_panel(
            "DISKS"
        )

        hardware_layout.addWidget(cpu_panel, 0, 0)
        hardware_layout.addWidget(gpu_panel, 0, 1)
        hardware_layout.addWidget(disk_panel, 0, 2)

        main_layout.addLayout(hardware_layout, stretch=1)

    @staticmethod
    def _create_info_panel(title: str) -> tuple[QFrame, QLabel]:
        """Создаёт информационную панель."""

        panel = QFrame()
        panel.setObjectName("HardwareCard")
        panel.setMinimumHeight(140)

        layout = QVBoxLayout(panel)
        layout.setContentsMargins(18, 16, 18, 16)
        layout.setSpacing(12)

        title_label = QLabel(title)
        title_label.setObjectName("SectionTitle")

        info_label = QLabel("Waiting for data...")
        info_label.setObjectName("SecondaryText")
        info_label.setWordWrap(True)

        layout.addWidget(title_label)
        layout.addWidget(info_label)
        layout.addStretch()

        return panel, info_label

    def update_snapshot(self, snapshot: SystemSnapshot) -> None:
        """Обновляет интерфейс данными снимка системы."""

        self._update_cpu(snapshot)
        self._update_ram(snapshot)
        self._update_gpu(snapshot)
        self._update_hardware(snapshot)

    def _update_cpu(self, snapshot: SystemSnapshot) -> None:
        """Обновляет показатели процессора."""

        cpu_usage = snapshot.cpu.cpu_usage

        self.cpu_card.set_data(
            f"{cpu_usage:.1f}",
            "Processor load",
        )

        self.cpu_graph.add_value(cpu_usage)

        cpu_static = snapshot.cpu_static

        self._cpu_info_label.setText(
            f"{cpu_static.name}\n"
            f"Physical cores: {cpu_static.physical_cores}\n"
            f"Logical cores: {cpu_static.logical_cores}"
        )

    def _update_ram(self, snapshot: SystemSnapshot) -> None:
        """Обновляет показатели оперативной памяти."""

        ram_used = snapshot.ram.ram_used
        ram_total = snapshot.ram.ram_total

        used_gb = ram_used / (1024 ** 2)
        total_gb = ram_total / (1024 ** 2)

        ram_percent = (
            ram_used / ram_total * 100
            if ram_total > 0
            else 0.0
        )

        self.ram_card.set_data(
            f"{used_gb:.1f}",
            f"of {total_gb:.1f} GB · {ram_percent:.1f}% used",
        )

    def _update_gpu(self, snapshot: SystemSnapshot) -> None:
        """Обновляет показатели видеокарты."""

        gpu = snapshot.gpu

        if gpu is None:
            self.gpu_card.set_data("--", "GPU unavailable")
            self.vram_card.set_data("--", "GPU unavailable")
            self.gpu_graph.set_data([])
            self._gpu_info_label.setText("GPU unavailable")
            return

        self.gpu_card.set_data(
            f"{gpu.gpu_usage:.1f}",
            "Graphics processor load",
        )

        vram_used = gpu.vram_used / 1024
        vram_total = gpu.vram_total / 1024

        self.vram_card.set_data(
            f"{vram_used:.1f}",
            f"of {vram_total:.1f} GB used",
        )

        self.gpu_graph.add_value(gpu.gpu_usage)
        self._gpu_info_label.setText(gpu.name)

    def _update_hardware(self, snapshot: SystemSnapshot) -> None:
        """Обновляет информацию о накопителях."""

        if not snapshot.disks:
            self._disk_info_label.setText("No disks detected")
            return

        disk_lines = []

        for disk in snapshot.disks:
            used_gb = disk.used / 1024 
            total_gb = disk.total / 1024

            disk_lines.append(
                f"{disk.mountpoint}: {disk.percent:.1f}% "
                f"({used_gb:.1f}/{total_gb:.1f} GB)"
            )

        self._disk_info_label.setText("\n".join(disk_lines))

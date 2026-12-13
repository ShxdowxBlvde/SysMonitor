
from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QProgressBar,
    QScrollArea,
    QSizePolicy,
    QVBoxLayout,
    QWidget,
)

from sysmonitor.core.models import DiskInfo, SystemSnapshot
from sysmonitor.ui.styles import COLORS


class DiskPage(QWidget):
    """Страница мониторинга накопителей"""

    def __init__(self) -> None:
        super().__init__()

        self.setObjectName("DiskPage")
        self.setMinimumWidth(0)

        self._disk_cards: dict[
            str,
            tuple[
                QFrame,
                QLabel,
                QLabel,
                QLabel,
                QLabel,
                QLabel,
                QProgressBar,
            ],
        ] = {}

        self._disk_order: tuple[str, ...] = ()

        self._setup_ui()

    def _setup_ui(self) -> None:
        """Создаёт основную структуру страницы"""

        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)
        outer_layout.setSpacing(0)

        self._scroll_area = QScrollArea()
        self._scroll_area.setWidgetResizable(True)
        self._scroll_area.setFrameShape(QFrame.Shape.NoFrame)
        self._scroll_area.setHorizontalScrollBarPolicy(
            Qt.ScrollBarPolicy.ScrollBarAlwaysOff
        )

        self._scroll_area.setStyleSheet(
            f"""
            QScrollArea {{
                background-color: {COLORS["background"]};
                border: none;
            }}

            QScrollArea QWidget#DiskPageContent {{
                background-color: {COLORS["background"]};
            }}

            QScrollBar:vertical {{
                background: {COLORS["background"]};
                width: 8px;
                margin: 0;
            }}

            QScrollBar::handle:vertical {{
                background: {COLORS["border_hover"]};
                border-radius: 4px;
                min-height: 30px;
            }}

            QScrollBar::handle:vertical:hover {{
                background: {COLORS["text_secondary"]};
            }}

            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {{
                height: 0;
            }}

            QScrollBar::add-page:vertical,
            QScrollBar::sub-page:vertical {{
                background: {COLORS["background"]};
            }}
            """
        )

        self._scroll_area.viewport().setStyleSheet(
            f"background-color: {COLORS['background']};"
        )

        content = QWidget()
        content.setObjectName("DiskPageContent")
        content.setMinimumWidth(0)
        content.setStyleSheet(
            f"background-color: {COLORS['background']};"
        )

        content_layout = QVBoxLayout(content)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(16)

        section_title = QLabel("STORAGE DEVICES")
        section_title.setObjectName("SectionTitle")
        content_layout.addWidget(section_title)

        self._empty_label = QLabel(
            "No storage devices detected"
        )
        self._empty_label.setObjectName("SecondaryText")
        self._empty_label.setAlignment(
            Qt.AlignmentFlag.AlignCenter
        )
        self._empty_label.setMinimumHeight(140)

        content_layout.addWidget(self._empty_label)

        self._disks_layout = QGridLayout()
        self._disks_layout.setSpacing(15)
        self._disks_layout.setColumnStretch(0, 1)
        self._disks_layout.setColumnStretch(1, 1)

        content_layout.addLayout(self._disks_layout)
        content_layout.addStretch()

        self._scroll_area.setWidget(content)
        outer_layout.addWidget(self._scroll_area)

    def _create_disk_card(
        self,
        disk: DiskInfo,
    ) -> tuple[
        QFrame,
        QLabel,
        QLabel,
        QLabel,
        QLabel,
        QLabel,
        QProgressBar,
    ]:
        """Создаёт карточку одного накопителя"""

        card = QFrame()
        card.setObjectName("HardwareCard")
        card.setMinimumHeight(220)
        card.setSizePolicy(
            QSizePolicy.Policy.Expanding,
            QSizePolicy.Policy.Preferred,
        )

        layout = QVBoxLayout(card)
        layout.setContentsMargins(20, 16, 20, 16)
        layout.setSpacing(10)

        name_label = QLabel("—")
        name_label.setObjectName("SectionTitle")
        name_label.setWordWrap(True)

        mountpoint_label = QLabel("—")
        mountpoint_label.setObjectName("SecondaryText")
        mountpoint_label.setWordWrap(True)

        capacity_title = QLabel("TOTAL CAPACITY")
        capacity_title.setObjectName("MetricTitle")

        capacity_label = QLabel("—")
        capacity_label.setObjectName("MetricValue")

        progress_bar = QProgressBar()
        progress_bar.setRange(0, 100)
        progress_bar.setValue(0)
        progress_bar.setTextVisible(False)
        progress_bar.setFixedHeight(8)
        progress_bar.setStyleSheet(
            f"""
            QProgressBar {{
                background-color: {COLORS["surface_elevated"]};
                border: none;
                border-radius: 4px;
            }}

            QProgressBar::chunk {{
                background-color: {COLORS["accent"]};
                border-radius: 4px;
            }}
            """
        )

        details_layout = QHBoxLayout()
        details_layout.setSpacing(12)

        used_label = QLabel("Used: —")
        used_label.setObjectName("SecondaryText")

        free_label = QLabel("Free: —")
        free_label.setObjectName("SecondaryText")

        details_layout.addWidget(used_label)
        details_layout.addStretch()
        details_layout.addWidget(free_label)

        usage_label = QLabel("Usage: —")
        usage_label.setObjectName("DiskUsageLabel")

        layout.addWidget(name_label)
        layout.addWidget(mountpoint_label)
        layout.addWidget(capacity_title)
        layout.addWidget(capacity_label)
        layout.addWidget(progress_bar)
        layout.addLayout(details_layout)
        layout.addWidget(usage_label)

        self._update_card_labels(
            disk,
            name_label,
            mountpoint_label,
            capacity_label,
            used_label,
            free_label,
            usage_label,
            progress_bar,
        )

        return (
            card,
            name_label,
            mountpoint_label,
            capacity_label,
            used_label,
            free_label,
            progress_bar,
        )

    @staticmethod
    def _get_disk_key(disk: DiskInfo) -> str:
        """Возвращает уникальный ключ накопителя"""

        return f"{disk.device}|{disk.mountpoint}"

    @staticmethod
    def _format_capacity(value: int) -> str:
        """Преобразует объём из MB в GB"""

        if value <= 0:
            return "Not reported"

        return f"{value / 1024:.1f} GB"

    def _update_card_labels(
        self,
        disk: DiskInfo,
        name_label: QLabel,
        mountpoint_label: QLabel,
        capacity_label: QLabel,
        used_label: QLabel,
        free_label: QLabel,
        usage_label: QLabel,
        progress_bar: QProgressBar,
    ) -> None:
        """Обновляет значения накопителя"""

        name = disk.device or disk.mountpoint or "Unknown disk"
        name_label.setText(name)

        if disk.mountpoint and disk.mountpoint != name:
            mountpoint_label.setText(
                f"Mount point: {disk.mountpoint}"
            )
            mountpoint_label.setVisible(True)
        else:
            mountpoint_label.clear()
            mountpoint_label.setVisible(False)

        capacity_label.setText(
            self._format_capacity(disk.total)
        )

        used_label.setText(
            f"Used: {self._format_capacity(disk.used)}"
        )

        free_label.setText(
            f"Free: {self._format_capacity(disk.free)}"
        )

        if disk.total > 0:
            percent = max(0, min(100, round(disk.percent)))
            progress_bar.setValue(percent)
            usage_label.setText(
                f"Usage: {disk.percent:.1f}%"
            )
            progress_bar.setVisible(True)
        else:
            progress_bar.setValue(0)
            progress_bar.setVisible(False)
            usage_label.setText("Usage: Not reported")

    def update_snapshot(self, snapshot: SystemSnapshot) -> None:
        """Обновляет информацию о накопителях"""

        disks = snapshot.disks

        current_order = tuple(
            self._get_disk_key(disk)
            for disk in disks
        )

        self._empty_label.setVisible(not disks)

        current_keys = set(current_order)

        # Удаляем накопители, которые больше не обнаруживаются
        for key in list(self._disk_cards):
            if key not in current_keys:
                card = self._disk_cards.pop(key)[0]
                self._disks_layout.removeWidget(card)
                card.deleteLater()

        # Создаём карточки для новых накопителей
        for disk in disks:
            key = self._get_disk_key(disk)

            if key not in self._disk_cards:
                self._disk_cards[key] = self._create_disk_card(disk)

        # Перестраиваем сетку только при изменении списка дисков
        if current_order != self._disk_order:
            for card_data in self._disk_cards.values():
                self._disks_layout.removeWidget(card_data[0])

            for index, key in enumerate(current_order):
                card = self._disk_cards[key][0]

                row = index // 2
                column = index % 2

                self._disks_layout.addWidget(
                    card,
                    row,
                    column,
                )

            self._disk_order = current_order

        # Обновляем значения без пересоздания карточек
        for disk in disks:
            key = self._get_disk_key(disk)

            (
                _,
                name_label,
                mountpoint_label,
                capacity_label,
                used_label,
                free_label,
                progress_bar,
            ) = self._disk_cards[key]

            usage_label = self._find_usage_label(
                progress_bar
            )

            self._update_card_labels(
                disk,
                name_label,
                mountpoint_label,
                capacity_label,
                used_label,
                free_label,
                usage_label,
                progress_bar,
            )

    @staticmethod
    def _find_usage_label(
        progress_bar: QProgressBar,
    ) -> QLabel:
        """Находит подпись процента заполнения в карточке"""

        card = progress_bar.parentWidget()

        if card is None:
            raise RuntimeError("Disk card has no parent widget")

        labels = card.findChildren(QLabel)

        for label in labels:
            if label.objectName() == "DiskUsageLabel":
                return label

        raise RuntimeError("Disk usage label was not found")

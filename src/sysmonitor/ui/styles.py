
COLORS: dict[str, str] = {
    # Backgrounds
    "background": "#0B0E12",
    "sidebar": "#0E1217",
    "surface": "#141A21",
    "surface_elevated": "#1C2530",

    # Borders
    "border": "#2A3542",
    "border_hover": "#3B4A5C",

    # Text
    "text_primary": "#F1F5F9",
    "text_secondary": "#8D9AA9",

    # Accent
    "accent": "#35D07F",
    "accent_hover": "#52E394",
    "accent_muted": "#193A2B",

    # Status
    "success": "#35D07F",
    "warning": "#F0B84B",
    "danger": "#F06464",
}


def get_stylesheet() -> str:
    """Возвращает глобальную таблицу стилей приложения."""

    return f"""
    /* =================================
       Global
    ================================= */

    QWidget {{
        color: {COLORS["text_primary"]};
        font-family: "Segoe UI";
        font-size: 10pt;
    }}

    QMainWindow {{
        background-color: {COLORS["background"]};
    }}

    /* =================================
       Main containers
    ================================= */

    #MainContainer {{
        background-color: {COLORS["background"]};
    }}

    #Sidebar {{
        background-color: {COLORS["sidebar"]};
        border-right: 1px solid {COLORS["border"]};
    }}

    #ContentArea {{
        background-color: {COLORS["background"]};
    }}

    /* =================================
       Navigation
    ================================= */

    QPushButton#NavButton {{
        background-color: transparent;
        color: {COLORS["text_secondary"]};
        border: none;
        border-left: 3px solid transparent;
        border-radius: 6px;
        padding: 11px 14px;
        text-align: left;
    }}

    QPushButton#NavButton:hover {{
        background-color: {COLORS["surface"]};
        color: {COLORS["text_primary"]};
    }}

    QPushButton#NavButton[active="true"] {{
        background-color: {COLORS["accent_muted"]};
        color: {COLORS["accent"]};
        font-weight: bold;
        border-left: 3px solid {COLORS["accent"]};
    }}

    /* =================================
       Cards
    ================================= */

    QFrame#MetricCard {{
        background-color: {COLORS["surface"]};
        border: 1px solid {COLORS["border"]};
        border-radius: 10px;
    }}

    QFrame#HardwareCard {{
        background-color: {COLORS["surface"]};
        border: 1px solid {COLORS["border"]};
        border-radius: 10px;
    }}

    QFrame#MetricCard:hover,
    QFrame#HardwareCard:hover {{
        border-color: {COLORS["border_hover"]};
    }}

    /* =================================
       Page headers
    ================================= */

    QLabel#PageTitle {{
        color: {COLORS["text_primary"]};
        font-size: 20pt;
        font-weight: bold;
    }}

    QLabel#SectionTitle {{
        color: {COLORS["text_primary"]};
        font-size: 12pt;
        font-weight: bold;
    }}

    /* =================================
       Metric cards
    ================================= */

    QLabel#MetricValue {{
        color: {COLORS["text_primary"]};
        font-size: 24pt;
        font-weight: bold;
    }}

    QLabel#MetricTitle {{
        color: {COLORS["text_secondary"]};
        font-size: 10pt;
        font-weight: bold;
    }}

    QLabel#MetricUnit {{
        color: {COLORS["text_secondary"]};
        font-size: 11pt;
    }}

    QLabel#MetricSubtitle {{
        color: {COLORS["text_secondary"]};
        font-size: 9pt;
    }}

    /* =================================
       Sidebar labels
    ================================= */

    QLabel#AppLogo {{
        font-size: 19pt;
        font-weight: bold;
        color: {COLORS["text_primary"]};
    }}

    QLabel#SidebarSubtitle,
    QLabel#NavigationLabel,
    QLabel#SidebarFooter {{
        color: {COLORS["text_secondary"]};
        font-size: 8pt;
    }}

    QLabel#NavigationLabel {{
        font-weight: bold;
    }}

    /* =================================
       General labels
    ================================= */

    QLabel#SecondaryText {{
        color: {COLORS["text_secondary"]};
    }}

    QLabel#PlaceholderText {{
        color: {COLORS["text_secondary"]};
        font-size: 13pt;
    }}

    /* =================================
       Scrollbars
    ================================= */

    QScrollBar:vertical {{
        background-color: transparent;
        width: 8px;
        margin: 0;
    }}

    QScrollBar::handle:vertical {{
        background-color: {COLORS["border"]};
        border-radius: 4px;
        min-height: 30px;
    }}

    QScrollBar::handle:vertical:hover {{
        background-color: {COLORS["border_hover"]};
    }}

    QScrollBar::add-line:vertical,
    QScrollBar::sub-line:vertical {{
        height: 0;
    }}

    QScrollBar:horizontal {{
        background-color: transparent;
        height: 8px;
        margin: 0;
    }}

    QScrollBar::handle:horizontal {{
        background-color: {COLORS["border"]};
        border-radius: 4px;
        min-width: 30px;
    }}

    QScrollBar::handle:horizontal:hover {{
        background-color: {COLORS["border_hover"]};
    }}

    QScrollBar::add-line:horizontal,
    QScrollBar::sub-line:horizontal {{
        width: 0;
    }}

    /* =================================
       Tooltips
    ================================= */

    QToolTip {{
        background-color: {COLORS["surface_elevated"]};
        color: {COLORS["text_primary"]};
        border: 1px solid {COLORS["border"]};
        padding: 5px;
        border-radius: 4px;
    }}


    QLabel#CPUOverviewValue {{
        color: #35D07F;
        font-size: 34px;
        font-weight: 700;
    }}

    QLabel#CPUProcessorName {{
        color: #F1F5F9;
        font-size: 17px;
        font-weight: 600;
    }}

    QLabel#SpecificationValue {{
        color: #F1F5F9;
        font-size: 13px;
        font-weight: 600;
    }}

    
        /* =================================
       History controls
    ================================= */

    QComboBox {{
        background-color: #141A21;
        color: #F1F5F9;
        border: 1px solid #2A3542;
        border-radius: 6px;
        padding: 8px 12px;
        min-width: 110px;
    }}

    QComboBox:hover {{
        border-color: #3B4A5C;
    }}

    QComboBox::drop-down {{
        border: none;
        width: 24px;
    }}

    QComboBox QAbstractItemView {{
        background-color: #141A21;
        color: #F1F5F9;
        selection-background-color: #193A2B;
        selection-color: #35D07F;
        border: 1px solid #2A3542;
    }}

    QPushButton#DangerButton {{
        background-color: #2A171A;
        color: #F06464;
        border: 1px solid #633039;
        border-radius: 6px;
        padding: 9px 14px;
        font-weight: bold;
    }}

    QPushButton#DangerButton:hover {{
        background-color: #3A1D22;
        border-color: #F06464;
    }}

    QPushButton#DangerButton:disabled {{
        color: #8D9AA9;
        background-color: #141A21;
        border-color: #2A3542;
    }}
    """

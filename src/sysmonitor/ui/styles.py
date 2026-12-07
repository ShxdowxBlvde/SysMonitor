
COLORS: dict[str, str] = {
    "background": "#18191D",
    "surface": "#222429",
    "surface_elevated": "#2B2E34",
    "border": "#383B43",
    "text_primary": "#E5E7EB",
    "text_secondary": "#9298A3",
    "accent": "#5B9BD5",
    "accent_hover": "#70ADE5",
    "success": "#55B88A",
    "warning": "#E5B567",
    "danger": "#D66B6B",
}


def get_stylesheet() -> str:
    """Возвращает глобальную таблицу стилей приложения."""

    return f"""
    /* Main application */

    QWidget {{
        color: {COLORS["text_primary"]};
        font-family: "Segoe UI";
        font-size: 10pt;
    }}

    QMainWindow {{
        background-color: {COLORS["background"]};
    }}

    /* Main containers */

    #MainContainer {{
        background-color: {COLORS["background"]};
    }}

    #Sidebar {{
        background-color: {COLORS["surface"]};
        border-right: 1px solid {COLORS["border"]};
    }}

    #ContentArea {{
        background-color: {COLORS["background"]};
    }}

    /* Navigation buttons */

    QPushButton#NavButton {{
        background-color: transparent;
        color: {COLORS["text_secondary"]};
        border: none;
        border-radius: 6px;
        padding: 11px 14px;
        text-align: left;
    }}

    QPushButton#NavButton:hover {{
        background-color: {COLORS["surface_elevated"]};
        color: {COLORS["text_primary"]};
    }}

    QPushButton#NavButton[active="true"] {{
        background-color: {COLORS["surface_elevated"]};
        color: {COLORS["accent"]};
        font-weight: bold;
        border-left: 3px solid {COLORS["accent"]};
    }}

    /* Cards */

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

    /* Labels */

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

    QLabel#MetricValue {{
        color: {COLORS["text_primary"]};
        font-size: 24pt;
        font-weight: bold;
    }}

    QLabel#SecondaryText {{
        color: {COLORS["text_secondary"]};
    }}

    /* Scrollbars */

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
        background-color: {COLORS["text_secondary"]};
    }}

    QScrollBar::add-line:vertical,
    QScrollBar::sub-line:vertical {{
        height: 0;
    }}

    QScrollBar:horizontal {{
        background-color: transparent;
        height: 8px;
    }}

    QScrollBar::handle:horizontal {{
        background-color: {COLORS["border"]};
        border-radius: 4px;
        min-width: 30px;
    }}

    /* Tooltips */

    QToolTip {{
        background-color: {COLORS["surface_elevated"]};
        color: {COLORS["text_primary"]};
        border: 1px solid {COLORS["border"]};
        padding: 5px;
        border-radius: 4px;
    }}

    QLabel#AppLogo {{
        font-size: 19pt;
        font-weight: bold;
        color: #E5E7EB;
    }}

    QLabel#SidebarSubtitle {{
        font-size: 8pt;
        color: #9298A3;
    }}

    QLabel#NavigationLabel {{
        font-size: 8pt;
        font-weight: bold;
        color: #9298A3;
    }}

    QLabel#SidebarFooter {{
        font-size: 8pt;
        color: #9298A3;
    }}

    QLabel#PlaceholderText {{
        font-size: 13pt;
        color: #9298A3;
    }}
    QLabel#MetricTitle {{
        color: #9298A3;
        font-size: 10pt;
        font-weight: bold;
    }}

    QLabel#MetricUnit {{
        color: #9298A3;
        font-size: 11pt;
    }}

    QLabel#MetricSubtitle {{
        color: #9298A3;
        font-size: 9pt;
    }}



    """




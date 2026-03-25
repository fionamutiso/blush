from PyQt6.QtGui import QColor


PALETTE = {
    "window_bg": "#FDF1F5",
    "header_bg": "#E9B8C7",
    "panel_bg": "#F8DCE4",
    "editor_bg": "#FFFFFF",
    "border": "#D9D9DF",
    "accent": "#D98FA8",
    "accent_hover": "#CA7E99",
    "text": "#3D3140",
    "muted_text": "#6E5D70",
    "selection": "#F4C4D3",
}


def with_alpha(hex_color: str, alpha: int) -> str:
    color = QColor(hex_color)
    color.setAlpha(alpha)
    return color.name(QColor.NameFormat.HexArgb)


def stylesheet() -> str:
    shadow_color = with_alpha("#B9738A", 40)
    return f"""
    QMainWindow {{
        background-color: {PALETTE["window_bg"]};
    }}
    QMenuBar {{
        background-color: {PALETTE["header_bg"]};
        color: {PALETTE["text"]};
        border-bottom: 1px solid {PALETTE["border"]};
        padding: 4px;
        font-family: "Segoe UI", "Inter", "Poppins", sans-serif;
        font-size: 10pt;
    }}
    QMenuBar::item {{
        spacing: 6px;
        padding: 6px 10px;
        border-radius: 8px;
    }}
    QMenuBar::item:selected {{
        background-color: {PALETTE["accent"]};
        color: white;
    }}
    QMenu {{
        background-color: {PALETTE["panel_bg"]};
        border: 1px solid {PALETTE["border"]};
        color: {PALETTE["text"]};
        padding: 6px;
    }}
    QMenu::item {{
        padding: 6px 20px;
        border-radius: 6px;
    }}
    QMenu::item:selected {{
        background-color: {PALETTE["accent"]};
        color: white;
    }}
    QStatusBar {{
        background-color: {PALETTE["panel_bg"]};
        border-top: 1px solid {PALETTE["border"]};
        color: {PALETTE["muted_text"]};
    }}
    QTabWidget::pane {{
        border: 1px solid {PALETTE["border"]};
        background-color: {PALETTE["editor_bg"]};
        border-radius: 12px;
    }}
    QTabBar::tab {{
        background-color: {PALETTE["panel_bg"]};
        color: {PALETTE["text"]};
        border: 1px solid {PALETTE["border"]};
        border-top-left-radius: 10px;
        border-top-right-radius: 10px;
        padding: 8px 14px;
        margin-right: 4px;
        min-width: 110px;
    }}
    QTabBar::tab:selected {{
        background-color: {PALETTE["accent"]};
        color: white;
    }}
    QDockWidget {{
        titlebar-close-icon: none;
        titlebar-normal-icon: none;
        font-family: "Segoe UI", "Inter", "Poppins", sans-serif;
        color: {PALETTE["text"]};
    }}
    QDockWidget::title {{
        background-color: {PALETTE["header_bg"]};
        border: 1px solid {PALETTE["border"]};
        border-bottom: none;
        border-top-left-radius: 10px;
        border-top-right-radius: 10px;
        padding: 7px 10px;
    }}
    QTreeView {{
        background-color: {PALETTE["panel_bg"]};
        border: 1px solid {PALETTE["border"]};
        border-bottom-left-radius: 10px;
        border-bottom-right-radius: 10px;
        padding: 6px;
        color: {PALETTE["text"]};
        alternate-background-color: #F4D3DE;
        selection-background-color: {PALETTE["selection"]};
    }}
    QLineEdit {{
        background-color: white;
        border: 1px solid {PALETTE["border"]};
        border-radius: 9px;
        padding: 6px 8px;
        color: {PALETTE["text"]};
        selection-background-color: {PALETTE["selection"]};
    }}
    QPlainTextEdit {{
        background-color: {PALETTE["editor_bg"]};
        border: 1px solid {PALETTE["border"]};
        border-radius: 12px;
        color: {PALETTE["text"]};
        padding: 4px;
        selection-background-color: {PALETTE["selection"]};
        font-family: "Consolas", "Cascadia Mono", monospace;
        font-size: 10.5pt;
    }}
    QLabel {{
        color: {PALETTE["muted_text"]};
    }}
    QPushButton {{
        background-color: {PALETTE["accent"]};
        color: white;
        border: 1px solid {PALETTE["accent_hover"]};
        border-radius: 10px;
        padding: 6px 12px;
    }}
    QPushButton:hover {{
        background-color: {PALETTE["accent_hover"]};
    }}
    QWidget#PanelCard {{
        background-color: {PALETTE["panel_bg"]};
        border: 1px solid {PALETTE["border"]};
        border-radius: 12px;
    }}
    QWidget#PanelShadow {{
        border: 1px solid {shadow_color};
        border-radius: 12px;
    }}
    """

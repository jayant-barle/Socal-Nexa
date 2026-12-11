"""Centralized Qt stylesheet builder."""

from app.ui.theme.colors import COLORS
from app.ui.theme.typography import RADIUS_MD, RADIUS_SM


def build_stylesheet() -> str:
    """Return the application-wide QSS stylesheet."""
    c = COLORS
    return f"""
    QMainWindow, QWidget {{
        background-color: {c["bg_primary"]};
        color: {c["text_primary"]};
        font-family: "Segoe UI";
        font-size: 13px;
    }}

    QFrame#Sidebar {{
        background-color: {c["bg_secondary"]};
        border-right: 1px solid {c["border_subtle"]};
    }}

    QFrame#Header {{
        background-color: {c["bg_secondary"]};
        border-bottom: 1px solid {c["border_subtle"]};
    }}

    QFrame#Card, QFrame#StatCard, QFrame#EmptyState {{
        background-color: {c["bg_surface"]};
        border: 1px solid {c["border_subtle"]};
        border-radius: {RADIUS_MD}px;
    }}

    QLabel#PageTitle {{
        color: {c["text_primary"]};
        font-size: 20px;
        font-weight: 700;
        background: transparent;
    }}

    QLabel#PageDescription {{
        color: {c["text_secondary"]};
        font-size: 13px;
        background: transparent;
    }}

    QLabel#SectionTitle {{
        color: {c["text_primary"]};
        font-size: 15px;
        font-weight: 600;
        background: transparent;
    }}

    QLabel#SectionSubtitle, QLabel#MutedText {{
        color: {c["text_secondary"]};
        font-size: 12px;
        background: transparent;
    }}

    QLabel#SidebarSectionLabel {{
        color: {c["text_muted"]};
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 1px;
        padding: 8px 12px 4px 12px;
        background: transparent;
    }}

    QLabel#StatValue {{
        color: {c["text_primary"]};
        font-size: 24px;
        font-weight: 700;
        background: transparent;
    }}

    QLabel#Badge {{
        background-color: {c["accent_muted"]};
        color: {c["accent_primary"]};
        border: 1px solid {c["accent_primary"]};
        border-radius: {RADIUS_SM}px;
        padding: 3px 10px;
        font-size: 11px;
        font-weight: 600;
    }}

    QPushButton#NavItem {{
        background-color: transparent;
        color: {c["text_secondary"]};
        border: none;
        border-radius: {RADIUS_SM}px;
        padding: 9px 12px;
        text-align: left;
        font-size: 13px;
        font-weight: 500;
    }}

    QPushButton#NavItem:hover {{
        background-color: {c["bg_surface_hover"]};
        color: {c["text_primary"]};
    }}

    QPushButton#NavItem:checked {{
        background-color: {c["accent_muted"]};
        color: {c["accent_primary"]};
        border-left: 3px solid {c["accent_primary"]};
        font-weight: 600;
    }}

    QPushButton#PrimaryButton {{
        background-color: {c["accent_primary"]};
        color: {c["accent_text"]};
        border: none;
        border-radius: {RADIUS_SM}px;
        padding: 8px 16px;
        font-weight: 600;
    }}

    QPushButton#PrimaryButton:hover {{
        background-color: {c["accent_hover"]};
    }}

    QPushButton#PrimaryButton:disabled {{
        background-color: {c["bg_surface_hover"]};
        color: {c["text_muted"]};
    }}

    QPushButton#SecondaryButton {{
        background-color: {c["bg_surface"]};
        color: {c["text_primary"]};
        border: 1px solid {c["border_subtle"]};
        border-radius: {RADIUS_SM}px;
        padding: 8px 16px;
        font-weight: 500;
    }}

    QPushButton#SecondaryButton:hover {{
        background-color: {c["bg_surface_hover"]};
        border-color: {c["text_muted"]};
    }}

    QPushButton#SecondaryButton:disabled {{
        color: {c["text_muted"]};
    }}

    QLineEdit, QTextEdit, QPlainTextEdit, QComboBox, QSpinBox {{
        background-color: {c["bg_input"]};
        color: {c["text_primary"]};
        border: 1px solid {c["border_subtle"]};
        border-radius: {RADIUS_SM}px;
        padding: 7px 10px;
    }}

    QLineEdit:focus, QTextEdit:focus, QPlainTextEdit:focus, QComboBox:focus, QSpinBox:focus {{
        border-color: {c["border_focus"]};
    }}

    QTabWidget::pane {{
        border: 1px solid {c["border_subtle"]};
        border-radius: {RADIUS_MD}px;
        background-color: {c["bg_surface"]};
        padding: 12px;
    }}

    QTabBar::tab {{
        background-color: {c["bg_secondary"]};
        color: {c["text_secondary"]};
        border: 1px solid {c["border_subtle"]};
        border-bottom: none;
        border-top-left-radius: {RADIUS_SM}px;
        border-top-right-radius: {RADIUS_SM}px;
        padding: 8px 16px;
        margin-right: 4px;
    }}

    QTabBar::tab:selected {{
        background-color: {c["bg_surface"]};
        color: {c["accent_primary"]};
        font-weight: 600;
    }}

    QScrollArea {{
        border: none;
        background-color: transparent;
    }}

    QCheckBox {{
        spacing: 8px;
        color: {c["text_primary"]};
    }}

    QCheckBox::indicator {{
        width: 18px;
        height: 18px;
        border-radius: 4px;
        border: 1px solid {c["border_subtle"]};
        background-color: {c["bg_input"]};
    }}

    QCheckBox::indicator:checked {{
        background-color: {c["accent_primary"]};
        border-color: {c["accent_primary"]};
    }}
    """

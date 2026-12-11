"""Reusable status indicator dot + label."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QHBoxLayout, QLabel, QWidget

from app.ui.theme.colors import COLORS

_STATUS_COLOR_MAP = {
    "success": COLORS["status_success"],
    "warning": COLORS["status_warning"],
    "error": COLORS["status_error"],
    "info": COLORS["status_info"],
    "neutral": COLORS["status_neutral"],
}


class StatusIndicator(QWidget):
    """Compact status dot paired with descriptive text."""

    def __init__(
        self,
        text: str,
        *,
        status: str = "neutral",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, False)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self._dot = QLabel("●", self)
        self._label = QLabel(text, self)
        self._label.setObjectName("MutedText")

        layout.addWidget(self._dot)
        layout.addWidget(self._label)
        layout.addStretch(1)
        self.set_status(text, status)

    def set_status(self, text: str, status: str = "neutral") -> None:
        """Update status text and indicator color."""
        color = _STATUS_COLOR_MAP.get(status, COLORS["status_neutral"])
        self._dot.setStyleSheet(f"color: {color}; font-size: 11px; background: transparent;")
        self._label.setText(text)

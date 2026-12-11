"""Reusable styled action buttons."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QPushButton, QWidget


class ActionButton(QPushButton):
    """Consistent primary or secondary action button."""

    def __init__(
        self,
        text: str,
        *,
        variant: str = "primary",
        enabled: bool = True,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(text, parent)
        self.setObjectName("PrimaryButton" if variant == "primary" else "SecondaryButton")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setEnabled(enabled)

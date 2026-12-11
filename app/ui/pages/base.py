"""Scrollable base page container for consistent responsive layout."""

from PySide6.QtWidgets import QFrame, QScrollArea, QVBoxLayout, QWidget

from app.ui.theme.typography import SPACE_LG, SPACE_MD


class BasePage(QScrollArea):
    """Scrollable page wrapper that prevents content overlap on smaller windows."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)

        self._container = QWidget(self)
        self.content_layout = QVBoxLayout(self._container)
        self.content_layout.setContentsMargins(SPACE_LG, SPACE_LG, SPACE_LG, SPACE_LG)
        self.content_layout.setSpacing(SPACE_MD)
        self.setWidget(self._container)

    def finish_layout(self) -> None:
        """Push page content to the top by adding a trailing stretch."""
        self.content_layout.addStretch(1)

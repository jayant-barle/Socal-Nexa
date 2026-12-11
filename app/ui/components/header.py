"""Persistent top page header component."""

from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from app.ui.theme.typography import SPACE_LG, SPACE_MD, SPACE_XS


class Header(QFrame):
    """Displays the active page title, description, and workspace badge."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Header")
        layout = QHBoxLayout(self)
        layout.setContentsMargins(SPACE_LG, SPACE_MD, SPACE_LG, SPACE_MD)
        layout.setSpacing(SPACE_MD)

        text_col = QVBoxLayout()
        text_col.setSpacing(SPACE_XS)

        self.title_label = QLabel("Dashboard", self)
        self.title_label.setObjectName("PageTitle")

        self.description_label = QLabel("", self)
        self.description_label.setObjectName("PageDescription")

        text_col.addWidget(self.title_label)
        text_col.addWidget(self.description_label)

        self.badge_label = QLabel("UI Foundation", self)
        self.badge_label.setObjectName("Badge")

        layout.addLayout(text_col, stretch=1)
        layout.addWidget(self.badge_label)

    def set_page(self, title: str, description: str) -> None:
        """Update the displayed page title and description."""
        self.title_label.setText(title)
        self.description_label.setText(description)

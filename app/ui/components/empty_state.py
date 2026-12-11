"""Reusable empty state placeholder component."""

from PySide6.QtCore import Qt
from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget

from app.ui.theme.colors import COLORS
from app.ui.theme.typography import SPACE_LG, SPACE_SM


class EmptyState(QFrame):
    """Centered empty-state card for unpopulated or future-stage views."""

    def __init__(
        self,
        title: str,
        description: str,
        *,
        icon_text: str = "◇",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("EmptyState")
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setContentsMargins(SPACE_LG, SPACE_LG, SPACE_LG, SPACE_LG)
        layout.setSpacing(SPACE_SM)

        icon_label = QLabel(icon_text, self)
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        icon_label.setStyleSheet(
            f"color: {COLORS['accent_primary']}; font-size: 26px; background: transparent;"
        )

        title_label = QLabel(title, self)
        title_label.setObjectName("SectionTitle")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        desc_label = QLabel(description, self)
        desc_label.setObjectName("MutedText")
        desc_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        desc_label.setWordWrap(True)

        layout.addWidget(icon_label)
        layout.addWidget(title_label)
        layout.addWidget(desc_label)

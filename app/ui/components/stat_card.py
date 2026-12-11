"""Reusable metric and status summary card."""

from PySide6.QtWidgets import QFrame, QLabel, QVBoxLayout, QWidget

from app.ui.components.status_indicator import StatusIndicator
from app.ui.theme.typography import SPACE_MD, SPACE_XS


class StatCard(QFrame):
    """Card displaying a metric title, value, and optional status or subtitle."""

    def __init__(
        self,
        title: str,
        value: str,
        *,
        subtitle: str = "",
        status: str | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("StatCard")
        layout = QVBoxLayout(self)
        layout.setContentsMargins(SPACE_MD, SPACE_MD, SPACE_MD, SPACE_MD)
        layout.setSpacing(SPACE_XS)

        self.title_label = QLabel(title, self)
        self.title_label.setObjectName("MutedText")

        self.value_label = QLabel(value, self)
        self.value_label.setObjectName("StatValue")

        layout.addWidget(self.title_label)
        layout.addWidget(self.value_label)

        if status is not None:
            layout.addWidget(
                StatusIndicator(subtitle or status.title(), status=status, parent=self)
            )
        elif subtitle:
            sub = QLabel(subtitle, self)
            sub.setObjectName("MutedText")
            layout.addWidget(sub)

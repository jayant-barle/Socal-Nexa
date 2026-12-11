"""Reusable section headings, content cards, and toggle setting rows."""

from PySide6.QtWidgets import QCheckBox, QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from app.ui.theme.typography import SPACE_MD, SPACE_SM, SPACE_XS


class SectionHeading(QWidget):
    """Reusable section title with optional subtitle."""

    def __init__(
        self,
        title: str,
        subtitle: str = "",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(SPACE_XS)

        self.title_label = QLabel(title, self)
        self.title_label.setObjectName("SectionTitle")
        layout.addWidget(self.title_label)

        if subtitle:
            self.subtitle_label = QLabel(subtitle, self)
            self.subtitle_label.setObjectName("SectionSubtitle")
            self.subtitle_label.setWordWrap(True)
            layout.addWidget(self.subtitle_label)


class ContentCard(QFrame):
    """Reusable dark surface card container."""

    def __init__(self, title: str = "", parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self.setObjectName("Card")
        self.body_layout = QVBoxLayout(self)
        self.body_layout.setContentsMargins(SPACE_MD, SPACE_MD, SPACE_MD, SPACE_MD)
        self.body_layout.setSpacing(SPACE_SM)

        if title:
            heading = QLabel(title, self)
            heading.setObjectName("SectionTitle")
            self.body_layout.addWidget(heading)


class ToggleSettingRow(QWidget):
    """Reusable setting row with title, description, and checkbox toggle."""

    def __init__(
        self,
        title: str,
        description: str = "",
        *,
        checked: bool = False,
        enabled: bool = True,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, SPACE_XS, 0, SPACE_XS)
        layout.setSpacing(SPACE_MD)

        text_col = QVBoxLayout()
        text_col.setSpacing(2)
        title_label = QLabel(title, self)
        title_label.setStyleSheet("font-weight: 600; background: transparent;")
        text_col.addWidget(title_label)

        if description:
            desc_label = QLabel(description, self)
            desc_label.setObjectName("MutedText")
            desc_label.setWordWrap(True)
            text_col.addWidget(desc_label)

        self.checkbox = QCheckBox(self)
        self.checkbox.setChecked(checked)
        self.checkbox.setEnabled(enabled)

        layout.addLayout(text_col, stretch=1)
        layout.addWidget(self.checkbox)

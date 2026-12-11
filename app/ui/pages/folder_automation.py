"""Folder Automation placeholder screen."""

from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QWidget

from app.ui.components import (
    ActionButton,
    ContentCard,
    EmptyState,
    SectionHeading,
    StatusIndicator,
)
from app.ui.pages.base import BasePage
from app.ui.theme.typography import SPACE_MD


class FolderAutomationPage(BasePage):
    """Placeholder screen for local image/video folder automation."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self.content_layout.addWidget(
            SectionHeading(
                "Folder Automation",
                "Monitor a local media folder (folder scanning not implemented).",
            )
        )

        controls = ContentCard("Watched Folder")
        row = QHBoxLayout()
        row.setSpacing(SPACE_MD)
        folder_label = QLabel("Selected folder: None (placeholder)")
        folder_label.setObjectName("MutedText")
        row.addWidget(folder_label, stretch=1)
        row.addWidget(ActionButton("Select Folder (Not Implemented)", enabled=False))
        controls.body_layout.addLayout(row)

        meta_row = QHBoxLayout()
        meta_row.setSpacing(SPACE_MD)
        count_label = QLabel("Media count: 0 items")
        count_label.setObjectName("MutedText")
        filter_combo = QComboBox()
        filter_combo.addItems(["All Media", "Images Only", "Videos Only"])
        meta_row.addWidget(count_label)
        meta_row.addWidget(StatusIndicator("Processing Status: Idle", status="neutral"))
        meta_row.addStretch(1)
        meta_row.addWidget(filter_combo)
        controls.body_layout.addLayout(meta_row)

        self.content_layout.addWidget(controls)

        gallery_card = ContentCard("Media Gallery")
        gallery_card.body_layout.addWidget(
            EmptyState(
                "No media files indexed",
                "Images and videos from the selected folder will appear here once scanning "
                "is implemented.",
            )
        )
        self.content_layout.addWidget(gallery_card)
        self.finish_layout()

"""Content Studio placeholder screen."""

from PySide6.QtWidgets import QGridLayout, QLabel, QLineEdit, QTextEdit, QWidget

from app.ui.components import ActionButton, ContentCard, EmptyState, SectionHeading
from app.ui.pages.base import BasePage
from app.ui.theme.typography import SPACE_MD


class ContentStudioPage(BasePage):
    """Placeholder workspace for drafting captions, hashtags, and media previews."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self.content_layout.addWidget(
            SectionHeading(
                "Content Studio",
                "Draft post copy and preview media (AI generation not implemented).",
            )
        )

        grid = QGridLayout()
        grid.setSpacing(SPACE_MD)

        editor_card = ContentCard("Post Editor")
        caption_label = QLabel("Caption")
        caption_label.setObjectName("MutedText")
        caption_edit = QTextEdit()
        caption_edit.setPlaceholderText("Write or paste a post caption (placeholder)...")
        caption_edit.setMinimumHeight(140)

        hashtag_label = QLabel("Hashtags")
        hashtag_label.setObjectName("MutedText")
        hashtag_edit = QLineEdit()
        hashtag_edit.setPlaceholderText("#SocialNexa #Automation")

        generate_btn = ActionButton("Generate Content (Not Implemented)", enabled=False)

        editor_card.body_layout.addWidget(caption_label)
        editor_card.body_layout.addWidget(caption_edit)
        editor_card.body_layout.addWidget(hashtag_label)
        editor_card.body_layout.addWidget(hashtag_edit)
        editor_card.body_layout.addWidget(generate_btn)
        grid.addWidget(editor_card, 0, 0)

        preview_card = ContentCard("Content & Media Preview")
        preview_card.body_layout.addWidget(
            EmptyState(
                "No media or generated preview",
                "Attached images, videos, and formatted post previews will display here.",
            )
        )
        grid.addWidget(preview_card, 0, 1)

        self.content_layout.addLayout(grid)
        self.finish_layout()

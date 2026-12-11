"""Trend Discovery placeholder screen."""

from PySide6.QtWidgets import QComboBox, QHBoxLayout, QTabWidget, QVBoxLayout, QWidget

from app.ui.components import ActionButton, ContentCard, EmptyState, SectionHeading
from app.ui.pages.base import BasePage
from app.ui.theme.typography import SPACE_MD


class TrendsPage(BasePage):
    """Placeholder screen for Global and India trend discovery."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self.content_layout.addWidget(
            SectionHeading(
                "Trend Discovery",
                "Explore Global and Indian trends (placeholder — discovery not implemented).",
            )
        )

        controls_card = ContentCard()
        controls_row = QHBoxLayout()
        controls_row.setSpacing(SPACE_MD)

        category_filter = QComboBox()
        category_filter.addItems(["All Categories", "Technology", "Business", "Entertainment"])
        controls_row.addWidget(category_filter)
        controls_row.addStretch(1)
        controls_row.addWidget(ActionButton("Discover Trends (Not Implemented)", enabled=False))
        controls_card.body_layout.addLayout(controls_row)
        self.content_layout.addWidget(controls_card)

        tabs = QTabWidget()
        for label, desc in (
            ("Global Trends", "Global trend results will appear here once discovery is built."),
            (
                "India Trends",
                "India-specific trend results will appear here once discovery is built.",
            ),
        ):
            tab = QWidget()
            tab_layout = QVBoxLayout(tab)
            tab_layout.addWidget(EmptyState(f"No {label.lower()} loaded", desc))
            tabs.addTab(tab, label)

        self.content_layout.addWidget(tabs)
        self.finish_layout()

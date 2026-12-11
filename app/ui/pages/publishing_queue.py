"""Publishing Queue placeholder screen."""

from PySide6.QtWidgets import QTabWidget, QVBoxLayout, QWidget

from app.ui.components import EmptyState, SectionHeading
from app.ui.pages.base import BasePage


class PublishingQueuePage(BasePage):
    """Placeholder screen for Pending, Scheduled, Publishing, Published, and Failed queues."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self.content_layout.addWidget(
            SectionHeading(
                "Publishing Queue",
                "Inspect queued and completed posts (queue engine not implemented).",
            )
        )

        tabs = QTabWidget()
        for state in ("Pending", "Scheduled", "Publishing", "Published", "Failed"):
            tab = QWidget()
            layout = QVBoxLayout(tab)
            layout.addWidget(
                EmptyState(
                    f"No {state.lower()} posts",
                    f"Posts in the '{state}' state will be listed here in future stages.",
                )
            )
            tabs.addTab(tab, f"{state} (0)")

        self.content_layout.addWidget(tabs)
        self.finish_layout()

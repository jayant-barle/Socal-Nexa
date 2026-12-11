"""Scheduler placeholder screen."""

from PySide6.QtWidgets import QCalendarWidget, QGridLayout, QLabel, QWidget

from app.ui.components import ContentCard, EmptyState, SectionHeading, StatCard
from app.ui.pages.base import BasePage
from app.ui.theme.typography import SPACE_MD


class SchedulerPage(BasePage):
    """Placeholder screen for publishing schedule overview."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self.content_layout.addWidget(
            SectionHeading(
                "Scheduler",
                "Plan automated publishing windows (scheduling logic not implemented).",
            )
        )

        stats = QGridLayout()
        stats.setSpacing(SPACE_MD)
        stats.addWidget(StatCard("Daily Posting Limit", "0 / day", subtitle="Placeholder"), 0, 0)
        stats.addWidget(
            StatCard("Preferred Times", "Not Set", subtitle="e.g. 09:00, 14:00, 19:00"), 0, 1
        )
        stats.addWidget(
            StatCard(
                "Scheduling Status", "Inactive", subtitle="Disabled in Stage 02", status="neutral"
            ),
            0,
            2,
        )
        self.content_layout.addLayout(stats)

        grid = QGridLayout()
        grid.setSpacing(SPACE_MD)

        calendar_card = ContentCard("Schedule Calendar (Placeholder)")
        calendar = QCalendarWidget()
        calendar.setGridVisible(True)
        calendar_note = QLabel("Calendar preview only; no scheduled jobs are active.")
        calendar_note.setObjectName("MutedText")
        calendar_card.body_layout.addWidget(calendar)
        calendar_card.body_layout.addWidget(calendar_note)
        grid.addWidget(calendar_card, 0, 0)

        upcoming_card = ContentCard("Upcoming Schedule List")
        upcoming_card.body_layout.addWidget(
            EmptyState(
                "No scheduled slots",
                "Scheduled publishing times and queued posts will appear here.",
            )
        )
        grid.addWidget(upcoming_card, 0, 1)

        self.content_layout.addLayout(grid)
        self.finish_layout()

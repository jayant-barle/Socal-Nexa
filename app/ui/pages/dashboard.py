"""Dashboard overview screen (placeholder metrics and status)."""

from PySide6.QtWidgets import QGridLayout, QHBoxLayout, QLabel, QWidget

from app.ui.components import (
    ActionButton,
    ContentCard,
    EmptyState,
    SectionHeading,
    StatCard,
    StatusIndicator,
)
from app.ui.pages.base import BasePage
from app.ui.theme.typography import SPACE_MD


class DashboardPage(BasePage):
    """Overview dashboard displaying placeholder metrics, statuses, and quick actions."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self.content_layout.addWidget(
            SectionHeading("Publishing Overview", "Placeholder summary (Stage 02 UI shell)")
        )

        metrics_grid = QGridLayout()
        metrics_grid.setSpacing(SPACE_MD)
        metrics_grid.addWidget(
            StatCard("Posts Published Today", "0", subtitle="Placeholder count"), 0, 0
        )
        metrics_grid.addWidget(StatCard("Pending Posts", "0", subtitle="Queue not active"), 0, 1)
        metrics_grid.addWidget(StatCard("Failed Posts", "0", subtitle="No failures"), 0, 2)
        metrics_grid.addWidget(
            StatCard("Scheduled Posts", "0", subtitle="Scheduler inactive"), 0, 3
        )
        self.content_layout.addLayout(metrics_grid)

        status_grid = QGridLayout()
        status_grid.setSpacing(SPACE_MD)
        status_grid.addWidget(
            StatCard("Facebook Connection", "Offline", subtitle="Not Connected", status="neutral"),
            0,
            0,
        )
        status_grid.addWidget(
            StatCard("AI Engine", "Unconfigured", subtitle="Not Connected", status="neutral"),
            0,
            1,
        )
        status_grid.addWidget(
            StatCard("Automation", "Disabled", subtitle="Stage 02 Shell", status="warning"),
            0,
            2,
        )
        status_grid.addWidget(
            StatCard("Next Scheduled Post", "None", subtitle="No schedule configured"),
            0,
            3,
        )
        self.content_layout.addLayout(status_grid)

        lower_grid = QGridLayout()
        lower_grid.setSpacing(SPACE_MD)

        recent_card = ContentCard("Recent Activity")
        recent_card.body_layout.addWidget(
            EmptyState(
                "No recent activity",
                "Publishing and automation events will appear here once later stages are enabled.",
            )
        )
        lower_grid.addWidget(recent_card, 0, 0)

        upcoming_card = ContentCard("Upcoming Posts")
        upcoming_card.body_layout.addWidget(
            EmptyState(
                "No upcoming posts",
                "Scheduled posts from the publishing queue will appear here.",
            )
        )
        lower_grid.addWidget(upcoming_card, 0, 1)

        system_card = ContentCard("System Status")
        system_card.body_layout.addWidget(
            StatusIndicator("Desktop UI Shell: Active", status="success")
        )
        system_card.body_layout.addWidget(
            StatusIndicator("Database Layer: Not Implemented", status="neutral")
        )
        system_card.body_layout.addWidget(
            StatusIndicator("Browser Automation: Foundation Ready (Stopped)", status="info")
        )
        system_card.body_layout.addWidget(
            StatusIndicator("AI Providers: Not Implemented", status="neutral")
        )
        lower_grid.addWidget(system_card, 1, 0)

        actions_card = ContentCard("Quick Actions")
        actions_note = QLabel("Future workflow triggers (disabled in Stage 02).")
        actions_note.setObjectName("MutedText")
        actions_card.body_layout.addWidget(actions_note)
        btn_row = QHBoxLayout()
        btn_row.addWidget(ActionButton("Discover Trends (Not Implemented)", enabled=False))
        btn_row.addWidget(
            ActionButton("Create Post (Not Implemented)", variant="secondary", enabled=False)
        )
        btn_row.addStretch(1)
        actions_card.body_layout.addLayout(btn_row)
        lower_grid.addWidget(actions_card, 1, 1)

        self.content_layout.addLayout(lower_grid)
        self.finish_layout()

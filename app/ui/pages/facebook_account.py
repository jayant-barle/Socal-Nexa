"""Facebook Account placeholder screen."""

from PySide6.QtWidgets import QLabel, QWidget

from app.ui.components import ActionButton, ContentCard, SectionHeading, StatusIndicator
from app.ui.pages.base import BasePage


class FacebookAccountPage(BasePage):
    """Placeholder screen for Facebook Page connection and session details."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self.content_layout.addWidget(
            SectionHeading(
                "Facebook Account",
                "Manage Facebook Page connection (authentication not implemented).",
            )
        )

        conn_card = ContentCard("Connection Status")
        conn_card.body_layout.addWidget(
            StatusIndicator("Account Status: Not Connected", status="neutral")
        )
        conn_card.body_layout.addWidget(
            StatusIndicator("Session Status: No active session", status="neutral")
        )
        conn_card.body_layout.addWidget(
            ActionButton("Connect Account (Not Implemented)", enabled=False)
        )
        self.content_layout.addWidget(conn_card)

        page_card = ContentCard("Facebook Page Information (Placeholder)")
        for line in (
            "Page Name: Not connected",
            "Page ID: —",
            "Authentication Method: Browser session / Graph API (planned in later stages)",
        ):
            lbl = QLabel(line)
            lbl.setObjectName("MutedText")
            page_card.body_layout.addWidget(lbl)

        self.content_layout.addWidget(page_card)
        self.finish_layout()

"""Facebook Account connection and Page selection screen."""

from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QLineEdit, QWidget

from app.integrations.facebook.account_service import FacebookAccountService
from app.integrations.facebook.auth_detector import AuthDetectionResult, AuthStatus
from app.integrations.facebook.page_discovery import DiscoveredPage
from app.integrations.facebook.worker import FacebookBrowserWorker
from app.ui.components import (
    ActionButton,
    ContentCard,
    EmptyState,
    SectionHeading,
    StatusIndicator,
)
from app.ui.pages.base import BasePage
from app.ui.theme.typography import SPACE_MD


class FacebookAccountPage(BasePage):
    """Interactive Facebook connection, session verification, and Page selection UI."""

    def __init__(
        self,
        account_service: FacebookAccountService | None = None,
        worker: FacebookBrowserWorker | None = None,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self._service = account_service
        self._worker = worker
        self._discovered_pages: list[DiscoveredPage] = []
        self._current_auth: AuthDetectionResult | None = None

        self.content_layout.addWidget(
            SectionHeading(
                "Facebook Account",
                "Log in interactively via Chrome and select the Facebook Page for Social Nexa.",
            )
        )

        conn_card = ContentCard("Connection Status")
        self.connection_indicator = StatusIndicator("Status: Not Connected", status="neutral")
        self.verification_indicator = StatusIndicator(
            "Verification: Not Verified", status="neutral"
        )
        conn_card.body_layout.addWidget(self.connection_indicator)
        conn_card.body_layout.addWidget(self.verification_indicator)

        btn_row = QHBoxLayout()
        btn_row.setSpacing(SPACE_MD)
        self.connect_btn = ActionButton("Connect Facebook")
        self.refresh_btn = ActionButton("Refresh Connection", variant="secondary")
        self.disconnect_btn = ActionButton("Disconnect", variant="secondary", enabled=False)
        btn_row.addWidget(self.connect_btn)
        btn_row.addWidget(self.refresh_btn)
        btn_row.addWidget(self.disconnect_btn)
        btn_row.addStretch(1)
        conn_card.body_layout.addLayout(btn_row)
        self.content_layout.addWidget(conn_card)

        account_card = ContentCard("Account Information")
        self.account_name_label = QLabel("Account Name: —")
        self.account_id_label = QLabel("Account ID: —")
        self.last_verified_label = QLabel("Last Verified: —")
        for lbl in (self.account_name_label, self.account_id_label, self.last_verified_label):
            lbl.setObjectName("MutedText")
            account_card.body_layout.addWidget(lbl)
        self.content_layout.addWidget(account_card)

        pages_card = ContentCard("Facebook Page Selection")
        self.pages_combo = QComboBox()
        self.pages_combo.setEnabled(False)
        pages_card.body_layout.addWidget(self.pages_combo)

        page_btn_row = QHBoxLayout()
        page_btn_row.setSpacing(SPACE_MD)
        self.discover_btn = ActionButton("Discover Pages", variant="secondary", enabled=False)
        self.confirm_page_btn = ActionButton("Confirm Selected Page", enabled=False)
        self.change_page_btn = ActionButton("Change Page", variant="secondary", enabled=False)
        page_btn_row.addWidget(self.discover_btn)
        page_btn_row.addWidget(self.confirm_page_btn)
        page_btn_row.addWidget(self.change_page_btn)
        page_btn_row.addStretch(1)
        pages_card.body_layout.addLayout(page_btn_row)

        manual_row = QHBoxLayout()
        manual_row.setSpacing(SPACE_MD)
        self.manual_url_input = QLineEdit()
        self.manual_url_input.setPlaceholderText("Fallback: https://www.facebook.com/YourPageName")
        self.manual_validate_btn = ActionButton(
            "Verify Page URL", variant="secondary", enabled=False
        )
        manual_row.addWidget(self.manual_url_input, stretch=1)
        manual_row.addWidget(self.manual_validate_btn)
        pages_card.body_layout.addLayout(manual_row)

        self.pages_empty_state = EmptyState(
            "No Facebook Pages loaded",
            "Connect your Facebook account to discover accessible Pages or verify a Page URL.",
        )
        pages_card.body_layout.addWidget(self.pages_empty_state)
        self.content_layout.addWidget(pages_card)

        selected_card = ContentCard("Selected Facebook Page")
        self.selected_page_name_label = QLabel("Page Name: Not selected")
        self.selected_page_id_label = QLabel("Page ID: —")
        self.selected_page_url_label = QLabel("Page URL: —")
        for lbl in (
            self.selected_page_name_label,
            self.selected_page_id_label,
            self.selected_page_url_label,
        ):
            lbl.setObjectName("MutedText")
            selected_card.body_layout.addWidget(lbl)
        self.content_layout.addWidget(selected_card)

        self._connect_signals()
        self._load_saved_state()
        self.finish_layout()

    def _connect_signals(self) -> None:
        self.connect_btn.clicked.connect(self.start_connect_workflow)
        self.refresh_btn.clicked.connect(self.refresh_connection)
        self.disconnect_btn.clicked.connect(self.disconnect_account)
        self.discover_btn.clicked.connect(self.discover_pages)
        self.confirm_page_btn.clicked.connect(self.confirm_selected_page)
        self.change_page_btn.clicked.connect(self.discover_pages)
        self.manual_validate_btn.clicked.connect(self.validate_manual_page)

        if self._worker is not None:
            self._worker.status_changed.connect(self._on_worker_status)
            self._worker.auth_completed.connect(self._on_auth_completed)
            self._worker.session_checked.connect(self._on_session_checked)
            self._worker.pages_discovered.connect(self._on_pages_discovered)
            self._worker.page_validated.connect(self._on_page_validated)
            self._worker.disconnected.connect(self._on_disconnected)
            self._worker.error_occurred.connect(self._on_worker_error)

    def _load_saved_state(self) -> None:
        if self._service is None:
            return
        saved = self._service.get_saved_account()
        if saved is None:
            return
        self.connection_indicator.set_status("Status: Page Connected (Saved)", "success")
        self.verification_indicator.set_status(
            "Verification: Saved session (click Refresh to verify)", "info"
        )
        self.account_name_label.setText(
            f"Account Name: {saved.account_display_name or 'Not exposed'}"
        )
        self.account_id_label.setText(f"Account ID: {saved.account_id or '—'}")
        self.last_verified_label.setText(f"Last Verified: {saved.last_verified_at or '—'}")
        self.selected_page_name_label.setText(f"Page Name: {saved.page_name}")
        self.selected_page_id_label.setText(f"Page ID: {saved.page_id}")
        self.selected_page_url_label.setText(f"Page URL: {saved.page_url or '—'}")
        self.disconnect_btn.setEnabled(True)
        self.change_page_btn.setEnabled(True)

    def start_connect_workflow(self) -> None:
        """Launch interactive Chrome Facebook login in the worker thread."""
        if self._worker is None:
            self.connection_indicator.set_status("Status: Connection Error", "error")
            return
        if not self._worker.enqueue("connect"):
            self.verification_indicator.set_status(
                "Verification: Authentication workflow already running", "warning"
            )
            return
        self.connect_btn.setEnabled(False)
        self.connection_indicator.set_status("Status: Browser Starting", "info")

    def refresh_connection(self) -> None:
        """Recheck whether the active Chrome session is still authenticated."""
        if self._worker is None:
            return
        self._worker.enqueue("refresh")

    def discover_pages(self) -> None:
        """Trigger Facebook Page discovery on the authenticated session."""
        if self._worker is None:
            return
        self._worker.enqueue("discover")

    def validate_manual_page(self) -> None:
        """Validate a user-supplied Facebook Page URL against the active session."""
        if self._worker is None:
            return
        url = self.manual_url_input.text().strip()
        if not url:
            self.verification_indicator.set_status(
                "Verification: Enter a Page URL first", "warning"
            )
            return
        self._worker.enqueue("validate_manual", url)

    def confirm_selected_page(self) -> None:
        """Explicitly confirm and save the currently selected Page."""
        if self._service is None or not self._discovered_pages:
            return
        idx = self.pages_combo.currentIndex()
        if idx < 0 or idx >= len(self._discovered_pages):
            return
        selected = self._discovered_pages[idx]
        account = self._service.confirm_page_selection(selected, auth_result=self._current_auth)
        self.connection_indicator.set_status("Status: Page Connected", "success")
        self.selected_page_name_label.setText(f"Page Name: {account.page_name}")
        self.selected_page_id_label.setText(f"Page ID: {account.page_id}")
        self.selected_page_url_label.setText(f"Page URL: {account.page_url or '—'}")
        self.last_verified_label.setText(f"Last Verified: {account.last_verified_at or '—'}")
        self.disconnect_btn.setEnabled(True)
        self.change_page_btn.setEnabled(True)

    def disconnect_account(self) -> None:
        """Mark saved Pages disconnected and safely stop the managed browser."""
        if self._service is not None:
            self._service.disconnect(close_browser=False)
        if self._worker is not None:
            self._worker.enqueue("disconnect")
        else:
            self._on_disconnected()

    def _on_worker_status(self, state_label: str, level: str) -> None:
        self.connection_indicator.set_status(f"Status: {state_label}", level)
        if state_label == "Verification Required":
            self.verification_indicator.set_status(
                "Verification: Complete checkpoint/MFA in Chrome", "warning"
            )

    def _on_auth_completed(self, auth: AuthDetectionResult, pages: list[DiscoveredPage]) -> None:
        self._current_auth = auth
        self.connect_btn.setEnabled(True)
        self.disconnect_btn.setEnabled(True)
        self.discover_btn.setEnabled(True)
        self.manual_validate_btn.setEnabled(True)

        self.connection_indicator.set_status("Status: Authenticated", "success")
        self.verification_indicator.set_status(f"Verification: {auth.reason}", "success")
        self.account_name_label.setText(f"Account Name: {auth.account_name or 'Not exposed'}")
        self.account_id_label.setText(f"Account ID: {auth.account_id or '—'}")
        self._on_pages_discovered(pages)

    def _on_session_checked(self, result: AuthDetectionResult) -> None:
        if result.status == AuthStatus.AUTHENTICATED:
            self._current_auth = result
            self.connection_indicator.set_status("Status: Authenticated", "success")
            self.verification_indicator.set_status(
                "Verification: Active session verified", "success"
            )
            self.discover_btn.setEnabled(True)
            self.manual_validate_btn.setEnabled(True)
        elif result.status == AuthStatus.SESSION_EXPIRED:
            self._current_auth = None
            self.connection_indicator.set_status("Status: Session Expired", "warning")
            self.verification_indicator.set_status(f"Verification: {result.reason}", "warning")
        else:
            self.connection_indicator.set_status("Status: Connection Error", "error")
            self.verification_indicator.set_status(f"Verification: {result.reason}", "error")

    def _on_pages_discovered(self, pages: list[DiscoveredPage]) -> None:
        self._discovered_pages = list(pages)
        self.pages_combo.clear()
        if not pages:
            self.pages_combo.setEnabled(False)
            self.confirm_page_btn.setEnabled(False)
            self.pages_empty_state.setVisible(True)
            self.connection_indicator.set_status("Status: Page Selection Required", "warning")
            return

        for page in pages:
            self.pages_combo.addItem(f"{page.page_name} ({page.page_id})")
        self.pages_combo.setEnabled(True)
        self.confirm_page_btn.setEnabled(True)
        self.pages_empty_state.setVisible(False)
        self.connection_indicator.set_status("Status: Page Selection Required", "info")

    def _on_page_validated(self, page: DiscoveredPage) -> None:
        self._discovered_pages = [page]
        self.pages_combo.clear()
        self.pages_combo.addItem(f"{page.page_name} ({page.page_id})")
        self.pages_combo.setEnabled(True)
        self.confirm_page_btn.setEnabled(True)
        self.pages_empty_state.setVisible(False)
        self.confirm_selected_page()

    def _on_disconnected(self) -> None:
        self._current_auth = None
        self._discovered_pages = []
        self.pages_combo.clear()
        self.pages_combo.setEnabled(False)
        self.confirm_page_btn.setEnabled(False)
        self.discover_btn.setEnabled(False)
        self.manual_validate_btn.setEnabled(False)
        self.change_page_btn.setEnabled(False)
        self.disconnect_btn.setEnabled(False)
        self.connect_btn.setEnabled(True)
        self.pages_empty_state.setVisible(True)

        self.connection_indicator.set_status("Status: Not Connected", "neutral")
        self.verification_indicator.set_status("Verification: Not Verified", "neutral")
        self.account_name_label.setText("Account Name: —")
        self.account_id_label.setText("Account ID: —")
        self.last_verified_label.setText("Last Verified: —")
        self.selected_page_name_label.setText("Page Name: Not selected")
        self.selected_page_id_label.setText("Page ID: —")
        self.selected_page_url_label.setText("Page URL: —")

    def _on_worker_error(self, message: str) -> None:
        self.connect_btn.setEnabled(True)
        self.connection_indicator.set_status("Status: Connection Error", "error")
        self.verification_indicator.set_status(f"Verification: {message}", "error")

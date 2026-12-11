"""Activity Logs viewer screen reading from the centralized log file."""

from pathlib import Path

from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLineEdit, QPlainTextEdit, QWidget

from app.ui.components import ActionButton, ContentCard, SectionHeading
from app.ui.pages.base import BasePage
from app.ui.theme.typography import SPACE_MD


class ActivityLogsPage(BasePage):
    """Displays centralized application logs with level filtering, search, and refresh."""

    def __init__(self, logs_dir: Path | None = None, parent: QWidget | None = None) -> None:
        super().__init__(parent)
        self._logs_dir = logs_dir

        self.content_layout.addWidget(
            SectionHeading(
                "Activity Logs",
                "Inspect timestamped INFO, WARNING, and ERROR entries from social_nexa.log.",
            )
        )

        controls = ContentCard()
        row = QHBoxLayout()
        row.setSpacing(SPACE_MD)

        self.level_filter = QComboBox()
        self.level_filter.addItems(["ALL", "INFO", "WARNING", "ERROR"])
        self.level_filter.currentTextChanged.connect(self.refresh_logs)

        self.search_input = QLineEdit()
        self.search_input.setPlaceholderText("Search log messages...")
        self.search_input.textChanged.connect(self.refresh_logs)

        refresh_btn = ActionButton("Refresh", variant="secondary")
        refresh_btn.clicked.connect(self.refresh_logs)

        row.addWidget(self.level_filter)
        row.addWidget(self.search_input, stretch=1)
        row.addWidget(refresh_btn)
        controls.body_layout.addLayout(row)
        self.content_layout.addWidget(controls)

        viewer_card = ContentCard("Log Output")
        self.log_viewer = QPlainTextEdit()
        self.log_viewer.setReadOnly(True)
        self.log_viewer.setMinimumHeight(340)
        viewer_card.body_layout.addWidget(self.log_viewer)
        self.content_layout.addWidget(viewer_card)

        self.refresh_logs()
        self.finish_layout()

    def refresh_logs(self) -> None:
        """Reload and filter lines from logs/social_nexa.log."""
        if self._logs_dir is None:
            self.log_viewer.setPlainText("No log directory configured.")
            return

        log_file = self._logs_dir / "social_nexa.log"
        if not log_file.exists():
            self.log_viewer.setPlainText("No log entries recorded yet.")
            return

        level = self.level_filter.currentText()
        query = self.search_input.text().strip().lower()

        try:
            lines = log_file.read_text(encoding="utf-8", errors="replace").splitlines()
        except OSError as exc:
            self.log_viewer.setPlainText(f"Unable to read log file: {exc}")
            return

        filtered: list[str] = []
        for line in lines[-500:]:
            if level != "ALL" and f"| {level}" not in line:
                continue
            if query and query not in line.lower():
                continue
            filtered.append(line)

        self.log_viewer.setPlainText(
            "\n".join(filtered) if filtered else "No matching log entries."
        )

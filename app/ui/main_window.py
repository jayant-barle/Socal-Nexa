"""Main desktop window with persistent sidebar, header, and stacked navigation."""

from dataclasses import dataclass
from pathlib import Path
from typing import TYPE_CHECKING

from PySide6.QtCore import Qt
from PySide6.QtGui import QColor, QIcon, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QHBoxLayout, QMainWindow, QStackedWidget, QVBoxLayout, QWidget

from app import __app_name__, __version__
from app.logging.logger import get_logger

if TYPE_CHECKING:
    from app.integrations.facebook.account_service import FacebookAccountService
    from app.integrations.facebook.worker import FacebookBrowserWorker
from app.ui.components import Header, Sidebar
from app.ui.pages import (
    ActivityLogsPage,
    AIConfigurationPage,
    AutomationSettingsPage,
    ContentStudioPage,
    DashboardPage,
    FacebookAccountPage,
    FolderAutomationPage,
    PublishingQueuePage,
    SchedulerPage,
    TrendsPage,
)
from app.ui.theme import COLORS, build_stylesheet

logger = get_logger("ui.main_window")


@dataclass(frozen=True)
class PageEntry:
    """Metadata and widget instance for a registered navigation screen."""

    key: str
    title: str
    description: str
    widget: QWidget


def _create_placeholder_icon() -> QIcon:
    """Create a minimal geometric application icon placeholder."""
    pixmap = QPixmap(32, 32)
    pixmap.fill(QColor(COLORS["bg_primary"]))
    painter = QPainter(pixmap)
    painter.setRenderHint(QPainter.RenderHint.Antialiasing)
    pen = QPen(QColor(COLORS["accent_primary"]), 2.5)
    painter.setPen(pen)
    painter.drawRoundedRect(4, 4, 24, 24, 6, 6)
    painter.drawLine(10, 21, 16, 11)
    painter.drawLine(16, 11, 22, 21)
    painter.end()
    return QIcon(pixmap)


class MainWindow(QMainWindow):
    """Persistent shell window hosting the sidebar, header, and ten screens."""

    def __init__(
        self,
        app_name: str = __app_name__,
        app_version: str = __version__,
        *,
        logs_dir: Path | None = None,
        facebook_service: "FacebookAccountService | None" = None,
        facebook_worker: "FacebookBrowserWorker | None" = None,
    ) -> None:
        super().__init__()
        self._logs_dir = logs_dir
        self._facebook_service = facebook_service
        self._facebook_worker = facebook_worker
        self._pages: dict[str, PageEntry] = {}
        self._current_page_key: str = ""

        self.setWindowTitle(app_name)
        self.setWindowIcon(_create_placeholder_icon())
        self.resize(1280, 800)
        self.setMinimumSize(920, 620)
        self.setStyleSheet(build_stylesheet())

        root = QWidget(self)
        root_layout = QHBoxLayout(root)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        self.sidebar = Sidebar(app_name=app_name, app_version=app_version, parent=root)
        self.sidebar.nav_requested.connect(self.navigate_to)

        right_col = QWidget(root)
        right_layout = QVBoxLayout(right_col)
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(0)

        self.header = Header(parent=right_col)
        self.stack = QStackedWidget(right_col)
        self.stack.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

        right_layout.addWidget(self.header)
        right_layout.addWidget(self.stack, stretch=1)

        root_layout.addWidget(self.sidebar)
        root_layout.addWidget(right_col, stretch=1)
        self.setCentralWidget(root)

        self._register_default_pages()
        self.navigate_to("dashboard")

    @property
    def current_page_key(self) -> str:
        """Return the key of the currently active screen."""
        return self._current_page_key

    @property
    def registered_pages(self) -> list[str]:
        """Return all registered screen keys in registration order."""
        return list(self._pages.keys())

    def _register_default_pages(self) -> None:
        specs = [
            (
                "dashboard",
                "Dashboard",
                "Overview of automation status, queue metrics, and recent activity.",
                "primary",
                "◈",
                DashboardPage(),
            ),
            (
                "trends",
                "Trend Discovery",
                "Explore Global and Indian trend feeds (placeholder).",
                "primary",
                "↗",
                TrendsPage(),
            ),
            (
                "content_studio",
                "Content Studio",
                "Draft captions, hashtags, and preview media assets (placeholder).",
                "primary",
                "✎",
                ContentStudioPage(),
            ),
            (
                "folder_automation",
                "Folder Automation",
                "Monitor local image and video folders (placeholder).",
                "primary",
                "◫",
                FolderAutomationPage(),
            ),
            (
                "publishing_queue",
                "Publishing Queue",
                "Review pending, scheduled, published, and failed posts (placeholder).",
                "primary",
                "☰",
                PublishingQueuePage(),
            ),
            (
                "scheduler",
                "Scheduler",
                "Configure posting limits and preferred publishing windows (placeholder).",
                "primary",
                "◷",
                SchedulerPage(),
            ),
            (
                "facebook_account",
                "Facebook Account",
                "Manage interactive Facebook login and Page selection.",
                "management",
                "◎",
                FacebookAccountPage(
                    account_service=self._facebook_service,
                    worker=self._facebook_worker,
                ),
            ),
            (
                "ai_configuration",
                "AI Configuration",
                "Configure local Ollama and cloud AI fallback providers (placeholder).",
                "management",
                "⚙",
                AIConfigurationPage(),
            ),
            (
                "automation_settings",
                "Automation Settings",
                "Control global automation toggles, pacing limits, and approval mode.",
                "management",
                "⊞",
                AutomationSettingsPage(),
            ),
            (
                "activity_logs",
                "Activity Logs",
                "Inspect timestamped application logs from the centralized logger.",
                "management",
                "▤",
                ActivityLogsPage(logs_dir=self._logs_dir),
            ),
        ]

        for key, title, description, section, icon_text, widget in specs:
            self.stack.addWidget(widget)
            self.sidebar.add_item(key, title, section=section, icon_text=icon_text)
            self._pages[key] = PageEntry(
                key=key,
                title=title,
                description=description,
                widget=widget,
            )

    def navigate_to(self, key: str) -> bool:
        """Switch the active screen without recreating the window."""
        entry = self._pages.get(key)
        if entry is None:
            logger.warning("Ignored navigation request to unknown screen '%s'.", key)
            return False

        self.stack.setCurrentWidget(entry.widget)
        self.sidebar.set_active_item(key)
        self.header.set_page(entry.title, entry.description)
        self._current_page_key = key
        return True

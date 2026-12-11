"""Main PySide6 application controller and minimal foundation window."""

from pathlib import Path

from PySide6.QtWidgets import QApplication

from app import __app_name__, __version__
from app.browser.browser_health import BrowserHealthStatus
from app.browser.browser_manager import BrowserManager
from app.browser.browser_session import BrowserSession
from app.core.config_manager import ConfigManager
from app.database.manager import DatabaseManager
from app.database.repositories.account_repository import AccountRepository
from app.database.repositories.settings_repository import SettingsRepository
from app.integrations.facebook.account_service import FacebookAccountService
from app.integrations.facebook.worker import FacebookBrowserWorker
from app.logging.logger import get_logger, setup_logging, shutdown_logging
from app.ui.main_window import MainWindow
from app.utils.paths import AppPaths, resolve_paths


class SocialNexaApplication:
    """Coordinates path setup, configuration, logging, and Qt lifecycle."""

    def __init__(
        self,
        qt_app: QApplication,
        *,
        paths: AppPaths | None = None,
    ) -> None:
        self.qt_app = qt_app
        self.paths = paths if paths is not None else resolve_paths(ensure_dirs=True)
        self.config_manager = ConfigManager(paths=self.paths)
        self.db_manager: DatabaseManager | None = None
        self.browser_manager = BrowserManager(paths=self.paths)
        self.facebook_service: FacebookAccountService | None = None
        self.facebook_worker: FacebookBrowserWorker | None = None
        self.window: MainWindow | None = None
        self.logger = get_logger("app")
        self._initialized = False
        self._shutdown_called = False

    def initialize(self) -> None:
        """Initialize configuration, logging, Qt metadata, and the main window."""
        if self._initialized:
            return

        config = self.config_manager.load()
        setup_logging(
            self.paths.logs_dir,
            level=config.get("logging_level", "INFO"),
        )
        self.logger = get_logger("app")

        db_path = Path(config.get("database_dir", str(self.paths.data_dir))) / "social_nexa.db"
        self.db_manager = DatabaseManager(db_path)
        self.db_manager.initialize()
        self.config_manager.attach_settings_repository(
            SettingsRepository(self.db_manager.connection)
        )
        config = self.config_manager.load()

        app_name = config.get("app_name", __app_name__)
        app_version = config.get("app_version", __version__)

        self.facebook_service = FacebookAccountService(
            self.browser_manager,
            AccountRepository(self.db_manager.connection),
        )
        self.facebook_worker = FacebookBrowserWorker(self.browser_manager)

        self.qt_app.setApplicationName(app_name)
        self.qt_app.setApplicationVersion(app_version)
        self.qt_app.aboutToQuit.connect(self.shutdown)

        self.window = MainWindow(
            app_name=app_name,
            app_version=app_version,
            logs_dir=self.paths.logs_dir,
            facebook_service=self.facebook_service,
            facebook_worker=self.facebook_worker,
        )
        self._initialized = True
        self.logger.info("Initialized %s v%s", app_name, app_version)

    def run(self) -> int:
        """Show the main window and start the Qt event loop."""
        if not self._initialized:
            self.initialize()

        if self.window is not None:
            self.window.show()

        try:
            return self.qt_app.exec()
        finally:
            self.shutdown()

    def shutdown(self) -> None:
        """Perform clean application shutdown."""
        if self._shutdown_called:
            return
        self._shutdown_called = True
        self.logger.info("Shutting down %s", __app_name__)
        if self.facebook_worker is not None:
            self.facebook_worker.stop_worker()
        self.browser_manager.stop()
        if self.db_manager is not None:
            self.db_manager.close()
        shutdown_logging()

    def request_browser_start(self) -> BrowserSession:
        """Controlled entry point for future modules to start Chrome on demand."""
        return self.browser_manager.start()

    def browser_health(self) -> BrowserHealthStatus:
        """Return current browser health status without launching Chrome."""
        return self.browser_manager.health_check()

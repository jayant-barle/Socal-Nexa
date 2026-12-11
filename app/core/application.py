"""Main PySide6 application controller and minimal foundation window."""

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont
from PySide6.QtWidgets import QApplication, QLabel, QMainWindow, QVBoxLayout, QWidget

from app import __app_name__, __version__
from app.core.config_manager import ConfigManager
from app.logging.logger import get_logger, setup_logging, shutdown_logging
from app.utils.paths import AppPaths, resolve_paths


class MainWindow(QMainWindow):
    """Temporary Stage 01 foundation window."""

    def __init__(self, app_name: str = __app_name__, app_version: str = __version__) -> None:
        super().__init__()
        self.setWindowTitle(app_name)
        self.setMinimumSize(720, 460)

        container = QWidget(self)
        layout = QVBoxLayout(container)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(10)

        title_label = QLabel(app_name, container)
        title_font = QFont()
        title_font.setPointSize(24)
        title_font.setBold(True)
        title_label.setFont(title_font)
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        subtitle_label = QLabel("AI-Powered Social Media Automation", container)
        subtitle_font = QFont()
        subtitle_font.setPointSize(12)
        subtitle_label.setFont(subtitle_font)
        subtitle_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        version_label = QLabel(f"v{app_version}", container)
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        layout.addWidget(title_label)
        layout.addWidget(subtitle_label)
        layout.addWidget(version_label)
        self.setCentralWidget(container)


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

        app_name = config.get("app_name", __app_name__)
        app_version = config.get("app_version", __version__)

        self.qt_app.setApplicationName(app_name)
        self.qt_app.setApplicationVersion(app_version)
        self.qt_app.aboutToQuit.connect(self.shutdown)

        self.window = MainWindow(app_name=app_name, app_version=app_version)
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
        shutdown_logging()

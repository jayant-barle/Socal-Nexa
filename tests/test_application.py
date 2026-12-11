"""Tests for Qt application metadata initialization and clean shutdown."""

import os
from pathlib import Path

from PySide6.QtWidgets import QApplication, QLabel

from app import __app_name__, __version__
from app.core.application import SocialNexaApplication
from app.utils.paths import resolve_paths


def test_application_metadata_and_window_initialization(tmp_path: Path) -> None:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    qt_app = QApplication.instance() or QApplication([])

    paths = resolve_paths(root_dir=tmp_path, ensure_dirs=True)
    controller = SocialNexaApplication(qt_app, paths=paths)
    controller.initialize()

    try:
        assert qt_app.applicationName() == __app_name__
        assert qt_app.applicationVersion() == __version__
        assert controller.window is not None
        assert controller.window.windowTitle() == __app_name__

        labels = [label.text() for label in controller.window.findChildren(QLabel)]
        assert __app_name__ in labels
        assert "AI-Powered Social Media Automation" in labels
        assert f"v{__version__}" in labels
    finally:
        controller.shutdown()

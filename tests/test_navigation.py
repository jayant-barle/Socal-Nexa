"""Tests for Stage 02 desktop UI shell, sidebar, and screen navigation."""

import os
from pathlib import Path

from PySide6.QtWidgets import QApplication

from app import __app_name__, __version__
from app.ui.main_window import MainWindow

EXPECTED_PAGES = [
    "dashboard",
    "trends",
    "content_studio",
    "folder_automation",
    "publishing_queue",
    "scheduler",
    "facebook_account",
    "ai_configuration",
    "automation_settings",
    "activity_logs",
]


def _get_qt_app() -> QApplication:
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    return QApplication.instance() or QApplication([])


def test_sidebar_and_all_ten_screens_registered(tmp_path: Path) -> None:
    _get_qt_app()
    window = MainWindow(app_name=__app_name__, app_version=__version__, logs_dir=tmp_path)

    assert window.registered_pages == EXPECTED_PAGES
    assert window.sidebar.item_keys() == EXPECTED_PAGES
    assert window.stack.count() == 10
    assert window.current_page_key == "dashboard"
    assert window.header.title_label.text() == "Dashboard"


def test_navigation_across_all_screens_updates_state_and_header(tmp_path: Path) -> None:
    _get_qt_app()
    window = MainWindow(app_name=__app_name__, app_version=__version__, logs_dir=tmp_path)

    for key in EXPECTED_PAGES:
        assert window.navigate_to(key) is True
        assert window.current_page_key == key

        entry = window._pages[key]
        assert window.stack.currentWidget() is entry.widget
        assert window.header.title_label.text() == entry.title
        assert window.header.description_label.text() == entry.description

        for item_key, item in window.sidebar._items.items():
            assert item.isChecked() is (item_key == key)


def test_sidebar_click_triggers_navigation(tmp_path: Path) -> None:
    _get_qt_app()
    window = MainWindow(app_name=__app_name__, app_version=__version__, logs_dir=tmp_path)

    window.sidebar._items["activity_logs"].click()
    assert window.current_page_key == "activity_logs"
    assert window.header.title_label.text() == "Activity Logs"


def test_invalid_navigation_is_handled_safely(tmp_path: Path) -> None:
    _get_qt_app()
    window = MainWindow(app_name=__app_name__, app_version=__version__, logs_dir=tmp_path)

    assert window.navigate_to("trends") is True
    assert window.navigate_to("nonexistent_screen") is False
    assert window.current_page_key == "trends"
    assert window.header.title_label.text() == "Trend Discovery"

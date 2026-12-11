"""Application entry point for Social Nexa."""

import sys

from PySide6.QtWidgets import QApplication

from app.core.application import SocialNexaApplication


def main(argv: list[str] | None = None) -> int:
    """Initialize and run the Social Nexa desktop application."""
    qt_app = QApplication.instance()
    if qt_app is None:
        qt_app = QApplication(argv if argv is not None else sys.argv)

    controller = SocialNexaApplication(qt_app)
    controller.initialize()
    return controller.run()


if __name__ == "__main__":
    raise SystemExit(main())

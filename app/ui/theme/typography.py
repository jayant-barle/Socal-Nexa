"""Typography and spacing tokens for Social Nexa."""

from PySide6.QtGui import QFont

FONT_FAMILY = "Segoe UI"

SPACE_XS = 4
SPACE_SM = 8
SPACE_MD = 16
SPACE_LG = 24

RADIUS_SM = 6
RADIUS_MD = 10


def make_font(size: int = 10, *, bold: bool = False) -> QFont:
    """Create a consistent application font."""
    font = QFont(FONT_FAMILY, size)
    font.setBold(bold)
    return font

"""Persistent sidebar navigation component."""

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QLabel, QPushButton, QVBoxLayout, QWidget

from app.ui.theme.colors import COLORS
from app.ui.theme.typography import SPACE_MD, SPACE_SM, SPACE_XS


class SidebarNavItem(QPushButton):
    """Single checkable navigation item inside the sidebar."""

    def __init__(
        self,
        key: str,
        label: str,
        icon_text: str = "•",
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(f"{icon_text}   {label}", parent)
        self.key = key
        self.setObjectName("NavItem")
        self.setCheckable(True)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def set_active(self, active: bool) -> None:
        """Set the active visual state of this navigation item."""
        self.setChecked(active)


class Sidebar(QFrame):
    """Persistent left navigation rail with primary and management sections."""

    nav_requested = Signal(str)

    def __init__(
        self,
        app_name: str,
        app_version: str,
        parent: QWidget | None = None,
    ) -> None:
        super().__init__(parent)
        self.setObjectName("Sidebar")
        self.setFixedWidth(240)
        self._items: dict[str, SidebarNavItem] = {}

        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(SPACE_MD, SPACE_MD, SPACE_MD, SPACE_MD)
        self._layout.setSpacing(SPACE_XS)

        logo = QLabel(app_name.upper(), self)
        logo.setStyleSheet(
            f"color: {COLORS['accent_primary']}; font-size: 16px; "
            "font-weight: 800; letter-spacing: 1.5px; padding: 4px 8px 12px 8px; "
            "background: transparent;"
        )
        self._layout.addWidget(logo)

        self._primary_layout = QVBoxLayout()
        self._primary_layout.setSpacing(SPACE_XS)
        self._layout.addLayout(self._primary_layout)

        mgmt_label = QLabel("MANAGEMENT", self)
        mgmt_label.setObjectName("SidebarSectionLabel")
        self._layout.addWidget(mgmt_label)

        self._management_layout = QVBoxLayout()
        self._management_layout.setSpacing(SPACE_XS)
        self._layout.addLayout(self._management_layout)

        self._layout.addStretch(1)

        version_label = QLabel(f"v{app_version}", self)
        version_label.setObjectName("MutedText")
        version_label.setStyleSheet(f"padding: {SPACE_SM}px 8px; background: transparent;")
        self._layout.addWidget(version_label)

    def add_item(
        self,
        key: str,
        label: str,
        *,
        section: str = "primary",
        icon_text: str = "•",
    ) -> SidebarNavItem:
        """Register and add a navigation item to the sidebar."""
        item = SidebarNavItem(key=key, label=label, icon_text=icon_text, parent=self)
        item.clicked.connect(lambda _checked=False, k=key: self.nav_requested.emit(k))
        self._items[key] = item

        target_layout = self._management_layout if section == "management" else self._primary_layout
        target_layout.addWidget(item)
        return item

    def set_active_item(self, key: str) -> None:
        """Mark the matching navigation item active and clear all others."""
        for item_key, item in self._items.items():
            item.set_active(item_key == key)

    def item_keys(self) -> list[str]:
        """Return all registered navigation item keys."""
        return list(self._items.keys())

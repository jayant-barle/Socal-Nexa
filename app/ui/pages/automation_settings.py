"""Automation Settings placeholder screen."""

from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLabel, QSpinBox, QWidget

from app.ui.components import ContentCard, SectionHeading, ToggleSettingRow
from app.ui.pages.base import BasePage
from app.ui.theme.typography import SPACE_MD


class AutomationSettingsPage(BasePage):
    """Visual controls for automation toggles, limits, and approval mode."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self.content_layout.addWidget(
            SectionHeading(
                "Automation Settings",
                "Visual automation controls (not connected to automation behavior in Stage 02).",
            )
        )

        toggles_card = ContentCard("Automation Toggles")
        toggles_card.body_layout.addWidget(
            ToggleSettingRow(
                "Global Automation",
                "Master switch for all automated discovery and publishing workflows.",
                checked=False,
            )
        )
        toggles_card.body_layout.addWidget(
            ToggleSettingRow(
                "Trend Automation",
                "Automatically draft posts from discovered Global and Indian trends.",
                checked=False,
            )
        )
        toggles_card.body_layout.addWidget(
            ToggleSettingRow(
                "Folder Automation",
                "Watch configured media folders and prepare posts for new assets.",
                checked=False,
            )
        )
        self.content_layout.addWidget(toggles_card)

        limits_card = ContentCard("Safety & Pacing Controls")

        limit_row = QHBoxLayout()
        limit_row.setSpacing(SPACE_MD)
        limit_label = QLabel("Daily Posting Limit")
        limit_spin = QSpinBox()
        limit_spin.setRange(0, 50)
        limit_spin.setValue(3)
        limit_row.addWidget(limit_label, stretch=1)
        limit_row.addWidget(limit_spin)
        limits_card.body_layout.addLayout(limit_row)

        interval_row = QHBoxLayout()
        interval_row.setSpacing(SPACE_MD)
        interval_label = QLabel("Minimum Publishing Interval (minutes)")
        interval_spin = QSpinBox()
        interval_spin.setRange(5, 1440)
        interval_spin.setValue(60)
        interval_row.addWidget(interval_label, stretch=1)
        interval_row.addWidget(interval_spin)
        limits_card.body_layout.addLayout(interval_row)

        approval_row = QHBoxLayout()
        approval_row.setSpacing(SPACE_MD)
        approval_label = QLabel("Approval Mode")
        approval_combo = QComboBox()
        approval_combo.addItems(["Manual Approval Required", "Auto-Approve Safe Posts"])
        approval_row.addWidget(approval_label, stretch=1)
        approval_row.addWidget(approval_combo)
        limits_card.body_layout.addLayout(approval_row)

        self.content_layout.addWidget(limits_card)
        self.finish_layout()

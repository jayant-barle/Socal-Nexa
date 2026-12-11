"""Screen registry for Social Nexa desktop UI."""

from app.ui.pages.activity_logs import ActivityLogsPage
from app.ui.pages.ai_configuration import AIConfigurationPage
from app.ui.pages.automation_settings import AutomationSettingsPage
from app.ui.pages.content_studio import ContentStudioPage
from app.ui.pages.dashboard import DashboardPage
from app.ui.pages.facebook_account import FacebookAccountPage
from app.ui.pages.folder_automation import FolderAutomationPage
from app.ui.pages.publishing_queue import PublishingQueuePage
from app.ui.pages.scheduler import SchedulerPage
from app.ui.pages.trends import TrendsPage

__all__ = [
    "AIConfigurationPage",
    "ActivityLogsPage",
    "AutomationSettingsPage",
    "ContentStudioPage",
    "DashboardPage",
    "FacebookAccountPage",
    "FolderAutomationPage",
    "PublishingQueuePage",
    "SchedulerPage",
    "TrendsPage",
]

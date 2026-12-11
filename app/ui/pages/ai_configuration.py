"""AI Configuration placeholder screen."""

from PySide6.QtWidgets import QComboBox, QLabel, QLineEdit, QWidget

from app.ui.components import ContentCard, SectionHeading, StatusIndicator
from app.ui.pages.base import BasePage


class AIConfigurationPage(BasePage):
    """Placeholder screen for local Ollama and cloud AI provider settings."""

    def __init__(self, parent: QWidget | None = None) -> None:
        super().__init__(parent)

        self.content_layout.addWidget(
            SectionHeading(
                "AI Configuration",
                "Configure local and cloud AI providers (integrations not implemented).",
            )
        )

        local_card = ContentCard("Local AI Provider (Ollama)")
        local_card.body_layout.addWidget(
            StatusIndicator("Ollama Status: Not Connected (placeholder)", status="neutral")
        )
        local_model_label = QLabel("Local Model (Placeholder)")
        local_model_label.setObjectName("MutedText")
        local_models = QComboBox()
        local_models.addItems(
            ["llama3.2 (placeholder)", "mistral (placeholder)", "qwen2.5 (placeholder)"]
        )
        local_card.body_layout.addWidget(local_model_label)
        local_card.body_layout.addWidget(local_models)
        self.content_layout.addWidget(local_card)

        cloud_card = ContentCard("Cloud AI Fallback Provider")
        cloud_provider_label = QLabel("Provider & Model (Placeholder)")
        cloud_provider_label.setObjectName("MutedText")
        cloud_models = QComboBox()
        cloud_models.addItems(["Disabled", "Gemini (placeholder)", "OpenAI (placeholder)"])

        api_key_label = QLabel("API Key (Masked placeholder — not saved or logged)")
        api_key_label.setObjectName("MutedText")
        api_key_input = QLineEdit()
        api_key_input.setEchoMode(QLineEdit.EchoMode.Password)
        api_key_input.setPlaceholderText("Enter API key in Stage 04+...")
        api_key_input.setEnabled(False)

        cloud_card.body_layout.addWidget(cloud_provider_label)
        cloud_card.body_layout.addWidget(cloud_models)
        cloud_card.body_layout.addWidget(api_key_label)
        cloud_card.body_layout.addWidget(api_key_input)
        self.content_layout.addWidget(cloud_card)

        self.finish_layout()

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8")

    # WhatsApp Cloud API
    whatsapp_verify_token: str = "budget-bot-verify-token"
    whatsapp_api_token: str = ""
    whatsapp_phone_number_id: str = ""
    whatsapp_app_secret: str = ""

    # Anthropic (Claude)
    anthropic_api_key: str = ""

    # OpenAI (Whisper)
    openai_api_key: str = ""

    # Google Sheets
    google_sheets_credentials_base64: str = ""

    # Stripe
    stripe_secret_key: str = ""
    stripe_webhook_secret: str = ""
    stripe_price_id: str = ""

    # Database
    database_url: str = "sqlite+aiosqlite:///./budget_bot.db"

    # App
    app_base_url: str = "http://localhost:8000"

    @property
    def whatsapp_api_url(self) -> str:
        return f"https://graph.facebook.com/v21.0/{self.whatsapp_phone_number_id}/messages"

    @property
    def whatsapp_media_url(self) -> str:
        return "https://graph.facebook.com/v21.0"


settings = Settings()

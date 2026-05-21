from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # AI Provider: "anthropic" or "openai"
    ai_provider: str = "anthropic"

    # Anthropic settings
    anthropic_api_key: str = ""
    anthropic_base_url: str = ""
    anthropic_model: str = "claude-3-5-sonnet-20241022"

    # OpenAI settings
    openai_api_key: str = ""
    openai_base_url: str = ""
    openai_model: str = "gpt-4o"

    # Common settings
    max_tokens: int = 4000
    temperature: float = 0.8

    # Feature flags
    mock_ai_mode: bool = False
    free_daily_quota: int = 3
    paid_daily_quota: int = 30

    # WeChat Pay (optional)
    wechat_appid: str = ""
    wechat_mchid: str = ""
    wechat_api_key: str = ""

    @property
    def active_api_key(self) -> str:
        if self.ai_provider == "openai":
            return self.openai_api_key
        return self.anthropic_api_key

    @property
    def active_base_url(self) -> str:
        if self.ai_provider == "openai":
            return self.openai_base_url
        return self.anthropic_base_url

    @property
    def active_model(self) -> str:
        if self.ai_provider == "openai":
            return self.openai_model
        return self.anthropic_model

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

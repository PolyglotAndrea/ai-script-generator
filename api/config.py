from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    anthropic_api_key: str = ""
    model_name: str = "claude-3-5-sonnet-20241022"
    max_tokens: int = 4000
    temperature: float = 0.8

    # Feature flags
    mock_ai_mode: bool = False  # 无 API Key 时使用 mock 数据
    free_daily_quota: int = 3
    paid_daily_quota: int = 30

    # WeChat Pay (optional)
    wechat_appid: str = ""
    wechat_mchid: str = ""
    wechat_api_key: str = ""

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()

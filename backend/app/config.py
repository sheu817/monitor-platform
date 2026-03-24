from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    """应用配置"""
    app_name: str = "Monitor Platform API"
    debug: bool = True

    # 数据库配置
    database_url: str = "sqlite:///./monitor.db"

    # 告警配置
    alert_webhook_url: str = ""  # IM机器人Webhook地址
    alert_email: str = ""

    class Config:
        env_file = ".env"


settings = Settings()
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    # 应用
    APP_NAME: str = "guorong-quiz"
    APP_ENV: str = "development"
    PUBLIC_BASE_URL: str = "http://localhost:8000"

    # 数据库
    DATABASE_URL: str = "sqlite:///./app/data/guorong.db"

    # 安全 / JWT
    JWT_SECRET: str = "dev-secret-change-me"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 720
    ADMIN_USERNAME: str = "admin"
    ADMIN_PASSWORD: str = "guorong123"
    REPORT_TOKEN_SECRET: str = "dev-report-secret"

    # 火山方舟
    ARK_API_KEY: str = ""
    ARK_BASE_URL: str = "https://ark.cn-beijing.volces.com/api/v3"
    ARK_MODEL: str = ""
    ARK_TIMEOUT: int = 60
    ARK_MAX_RETRIES: int = 2

    # 微信公众号
    WECHAT_TOKEN: str = ""
    WECHAT_APPID: str = ""
    WECHAT_SECRET: str = ""
    WECHAT_QRCODE_URL: str = "/assets/wechat_qrcode.png"

    # CORS
    CORS_ORIGINS: str = "http://localhost:5173,http://localhost:5174"

    @property
    def cors_origins_list(self) -> List[str]:
        return [o.strip() for o in self.CORS_ORIGINS.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

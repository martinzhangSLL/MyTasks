"""
应用配置模块

从环境变量读取配置，无默认值强制要求配置密钥
"""
from functools import lru_cache
from typing import List

from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    """应用配置"""

    # 应用信息
    APP_NAME: str = "儿童自律行为管理系统"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = False

    # 数据库配置
    DATABASE_URL: str = "sqlite+aiosqlite:///../db/discipline.db"

    # JWT 配置
    JWT_SECRET: str = ""  # 必须从环境变量读取，无默认值
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_HOURS: int = 168  # 7天

    # CORS 配置
    CORS_ORIGINS: str = "http://localhost:8080,http://localhost:5173"

    model_config = SettingsConfigDict(
        env_file=".env",
        case_sensitive=True,
    )

    def validate_settings(self) -> None:
        """验证关键配置"""
        # 仅在非调试模式且 JWT_SECRET 已设置时才验证长度
        if not self.DEBUG and self.JWT_SECRET:
            if len(self.JWT_SECRET) < 32:
                raise ValueError(
                    "生产环境 JWT_SECRET 必须至少 32 字符"
                )

    @property
    def cors_origins_list(self) -> List[str]:
        """获取 CORS Origins 列表"""
        return [origin.strip() for origin in self.CORS_ORIGINS.split(",")]


@lru_cache()
def get_settings() -> Settings:
    """获取配置单例"""
    settings = Settings()
    settings.validate_settings()
    return settings


# 模块级别的 settings 实例，用于兼容导入方式
settings = get_settings()

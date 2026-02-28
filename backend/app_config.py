import os
from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # LLM配置
    DEEPSEEK_API_KEY: str
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com"
    DEEPSEEK_MODEL: str = "deepseek-chat"
    
    # 数据库
    DATABASE_URL: str = "sqlite:///./crm.db"
    
    # API配置
    API_V1_PREFIX: str = "/api/v1"
    
    class Config:
        env_file = ".env"
        case_sensitive = True


settings = Settings()

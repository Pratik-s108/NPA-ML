from pydantic import BaseSettings
from typing import Optional
import os

class Settings(BaseSettings):
    # App settings
    APP_NAME: str = "NPA Prediction API"
    API_V1_STR: str = "/api"
    
    # Security settings
    SECRET_KEY: str = "your-secret-key-change-in-production"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 60 * 24 * 8  # 8 days
    REFRESH_TOKEN_EXPIRE_DAYS: int = 30
    ALGORITHM: str = "HS256"
    
    # Database settings
    DATABASE_URL: str = "sqlite:///./npa_prediction.db"
    
    # Email settings (for password reset)
    EMAILS_ENABLED: bool = False
    SMTP_TLS: bool = True
    SMTP_PORT: Optional[int] = None
    SMTP_HOST: Optional[str] = None
    SMTP_USER: Optional[str] = None
    SMTP_PASSWORD: Optional[str] = None
    EMAILS_FROM_EMAIL: Optional[str] = None
    EMAILS_FROM_NAME: Optional[str] = None
    
    # Model settings
    MODEL_PATH: str = "../ml/model.pkl"
    METRICS_PATH: str = "../ml/metrics.json"
    FEATURE_IMPORTANCE_PATH: str = "../ml/top_features.json"
    
    class Config:
        case_sensitive = True
        env_file = ".env"

settings = Settings()

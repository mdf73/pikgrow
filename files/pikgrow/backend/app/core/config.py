from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    APP_NAME: str = "Pikgrow"
    APP_VERSION: str = "1.0.0"
    ENVIRONMENT: str = "production"

    DATABASE_URL: str

    SECRET_KEY: str
    ALGORITHM: str = "HS256"
    ACCESS_TOKEN_EXPIRE_MINUTES: int = 10080  # 7 jours

    class Config:
        env_file = ".env"
        case_sensitive = True

settings = Settings()

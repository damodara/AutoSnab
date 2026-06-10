import os

from dotenv import load_dotenv

load_dotenv()


class Settings:
    DATABASE_URL: str = os.getenv(
        "DATABASE_URL",
        "postgresql+asyncpg://postgres:postgres@localhost:5432/cadastre_db",
    )
    SECRET_KEY: str = os.getenv("SECRET_KEY", "change_me")
    ALGORITHM: str = os.getenv("ALGORITHM", "HS256")
    ACCESS_TOKEN_EXPIRE_MINUTES: int = int(
        os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
    )
    EXTERNAL_SERVICE_URL: str = os.getenv(
        "EXTERNAL_SERVICE_URL", "http://localhost:8001/result"
    )
    APP_PORT: int = int(os.getenv("APP_PORT", "8000"))


settings = Settings()

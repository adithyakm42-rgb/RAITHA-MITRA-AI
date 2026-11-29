
from typing import List, Union

from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    PROJECT_NAME: str = "RAITHA MITRA AI Backend"
    API_V1_STR: str = "/api/v1"
    ENVIRONMENT: str = "development"
    VERSION: str = "1.0.0"

    # Database
    DATABASE_URL: str = "sqlite:///./raitha_mitra.db"

    # Government Data Source: data.gov.in
    DATA_GOV_IN_API_KEY: str = ""
    DATA_API_BASE_URL: str = "https://api.data.gov.in/resource"
    DATA_API_RESOURCE_ID: str = (
        "9ef84268-d588-465a-a308-a864a43d0070"
    )

    # CEDA Historical Agricultural Market Data
    CEDA_API_KEY: str = ""
    CEDA_BASE_URL: str = "https://api.ceda.ashoka.edu.in"

    # Data Synchronization
    DATA_SYNC_INTERVAL_MINUTES: int = 360
    DATA_FETCH_TIMEOUT_SECONDS: int = 30
    DATA_FETCH_MAX_RETRIES: int = 3
    DATA_FETCH_BACKOFF_FACTOR: float = 1.5

    # CORS
    BACKEND_CORS_ORIGINS: List[str] = [
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:3000",
        "http://localhost:8000",
    ]

    @field_validator("BACKEND_CORS_ORIGINS", mode="before")
    @classmethod
    def assemble_cors_origins(
        cls,
        v: Union[str, List[str]]
    ) -> List[str]:
        if isinstance(v, str) and not v.startswith("["):
            return [i.strip() for i in v.split(",")]
        elif isinstance(v, (list, str)):
            return v
        raise ValueError(v)

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        case_sensitive=True,
        extra="ignore"
    )


settings = Settings()

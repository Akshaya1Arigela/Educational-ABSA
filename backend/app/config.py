"""Application settings loaded from environment / .env files."""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

BASE_DIR = Path(__file__).resolve().parent.parent  # backend/
PROJECT_ROOT = BASE_DIR.parent                     # Educational-ABSA/


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=str(BASE_DIR / ".env"), env_file_encoding="utf-8", extra="ignore"
    )

    # App
    app_name: str = "EduConnect API"
    debug: bool = True
    cors_origins: str = "http://localhost:5173,http://127.0.0.1:5173"

    # Supabase
    supabase_url: str = ""
    supabase_key: str = ""            # anon / service-role key
    supabase_jwt_secret: str = ""     # Project Settings -> JWT Secret

    # Data / models
    dataset_path: Path = PROJECT_ROOT / "data" / "educational_absa_synthetic_5000.csv"
    aspect_path: Path = PROJECT_ROOT / "data" / "absa_aspect_dictionary.csv"
    models_dir: Path = PROJECT_ROOT / "models"
    active_model: str = "lexicon"     # lexicon | bilstm | bert

    @property
    def supabase_enabled(self) -> bool:
        return bool(self.supabase_url and self.supabase_key)

    @property
    def cors_origin_list(self) -> list[str]:
        return [o.strip() for o in self.cors_origins.split(",") if o.strip()]


@lru_cache
def get_settings() -> Settings:
    return Settings()


settings = get_settings()

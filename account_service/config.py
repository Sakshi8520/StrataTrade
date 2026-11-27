from pydantic_settings import BaseSettings,SettingsConfigDict
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parent/"account_service.env"

class Settings(BaseSettings):
	DATABASE_URL : str
	JWT_SECRET_KEY : str
	JWT_ALGORITHM : str = "HS256"

	model_config = SettingsConfigDict(env_file=ENV_FILE,extra="ignore")

settings = Settings()


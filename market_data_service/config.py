from pydantic_settings import BaseSettings,SettingsConfigDict
from pathlib import Path

ENV_FILE = Path(__file__).resolve().parent/"market_data.env"

class Settings(BaseSettings): 
	REDIS_URL : str
	MARKET_API_KEY : str
	JWT_SECRET_KEY : str
	SERVICE_NAME : str
	ALPACA_API_KEY : str
	ALPACA_SECRET_KEY : str
	JWT_ALGORITHM : str = "HS256"


	model_config = SettingsConfigDict(env_file=ENV_FILE,extra="ignore")

settings = Settings()
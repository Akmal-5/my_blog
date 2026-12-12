from pathlib import Path
from pydantic_settings import BaseSettings , SettingsConfigDict

ROOT = Path(__file__).resolve().parents[2]

class Settings (BaseSettings) :
    
    model_config = SettingsConfigDict(env_file = ROOT/".env")
        
    database_url : str
    secret_key : str
    upload_file : Path = ROOT / "uploads"
    
settings = Settings()
from pydantic_settings import BaseSettings
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

class Settings(BaseSettings):
    openai_api_key: str = "unused"
    groq_api_key: str
    mongo_uri: str
    mongo_db_name: str = "enterprise_search"
    jwt_secret: str
    jwt_algorithm: str = "HS256"
    faiss_index_dir: str = "./faiss_indexes"

    class Config:
        env_file = str(BASE_DIR / ".env")

settings = Settings()
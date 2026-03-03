import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    # Database
    DATABASE_HOST = os.getenv("DATABASE_HOST", "localhost")
    DATABASE_PORT = int(os.getenv("DATABASE_PORT", 5432))
    DATABASE_NAME = os.getenv("DATABASE_NAME", "nepse_intellitrade")
    DATABASE_USER = os.getenv("DATABASE_USER", "postgres")
    DATABASE_PASSWORD = os.getenv("DATABASE_PASSWORD", "")
    
    # Redis
    REDIS_HOST = os.getenv("REDIS_HOST", "localhost")
    REDIS_PORT = int(os.getenv("REDIS_PORT", 6379))
    
    # ML Models
    MODEL_VERSION = os.getenv("MODEL_VERSION", "v1.0")
    MODEL_PATH = os.getenv("MODEL_PATH", "./models/saved")
    DATA_RETENTION_DAYS = int(os.getenv("DATA_RETENTION_DAYS", 730)) # 2 years default
    
    # API
    API_HOST = os.getenv("API_HOST", "0.0.0.0")
    API_PORT = int(os.getenv("API_PORT", 8001))

settings = Settings()

import json
import os
from pydantic_settings import BaseSettings
from typing import List, Dict, Any

# Load configuration from config.json
config_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'config.json')
with open(config_path, 'r') as config_file:
    config_data = json.load(config_file)

class Settings(BaseSettings):
    # App settings
    PROJECT_NAME: str = config_data['app']['name']
    API_V1_STR: str = config_data['app']['api_prefix']
    DEBUG: bool = config_data['app']['debug']
    HOST: str = config_data['app']['host']
    PORT: int = config_data['app']['port']
    
    # Security settings
    SECRET_KEY: str = os.getenv("SECRET_KEY", config_data['security']['secret_key'])
    ALGORITHM: str = config_data['security']['algorithm']
    ACCESS_TOKEN_EXPIRE_MINUTES: int = config_data['security']['access_token_expire_minutes']
    
    # Firebase settings
    FIREBASE_PROJECT_ID: str = os.getenv("FIREBASE_PROJECT_ID", config_data['firebase']['project_id'])
    FIREBASE_PRIVATE_KEY_ID: str = os.getenv("FIREBASE_PRIVATE_KEY_ID", config_data['firebase']['private_key_id'])
    FIREBASE_PRIVATE_KEY: str = os.getenv("FIREBASE_PRIVATE_KEY", config_data['firebase']['private_key'])
    FIREBASE_CLIENT_EMAIL: str = os.getenv("FIREBASE_CLIENT_EMAIL", config_data['firebase']['client_email'])
    FIREBASE_CLIENT_ID: str = os.getenv("FIREBASE_CLIENT_ID", config_data['firebase']['client_id'])
    FIREBASE_CLIENT_CERT_URL: str = os.getenv("FIREBASE_CLIENT_CERT_URL", config_data['firebase']['client_cert_url'])
    FIREBASE_API_KEY: str = os.getenv("FIREBASE_API_KEY", config_data['firebase']['api_key'])
    FIREBASE_AUTH_DOMAIN: str = os.getenv("FIREBASE_AUTH_DOMAIN", config_data['firebase']['auth_domain'])
    FIREBASE_STORAGE_BUCKET: str = os.getenv("FIREBASE_STORAGE_BUCKET", config_data['firebase']['storage_bucket'])
    FIREBASE_MESSAGING_SENDER_ID: str = os.getenv("FIREBASE_MESSAGING_SENDER_ID", config_data['firebase']['messaging_sender_id'])
    FIREBASE_APP_ID: str = os.getenv("FIREBASE_APP_ID", config_data['firebase']['app_id'])
    
    # CORS settings
    CORS_ORIGINS: List[str] = config_data['cors']['allow_origins']
    CORS_ALLOW_CREDENTIALS: bool = config_data['cors']['allow_credentials']
    CORS_ALLOW_METHODS: List[str] = config_data['cors']['allow_methods']
    CORS_ALLOW_HEADERS: List[str] = config_data['cors']['allow_headers']
    
    # Database collections
    COLLECTIONS: Dict[str, str] = config_data['database']['collections']
    
    class Config:
        case_sensitive = True

settings = Settings()
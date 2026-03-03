import os
from dataclasses import dataclass


@dataclass
class Settings:
    app_name: str = "Gov Cloud Server Application API"
    api_prefix: str = "/api/v1"

    db_host: str = os.getenv("DB_HOST", "localhost")
    db_port: int = int(os.getenv("DB_PORT", "3306"))
    db_user: str = os.getenv("DB_USER", "root")
    db_password: str = os.getenv("DB_PASSWORD", "rootpassword")
    db_name: str = os.getenv("DB_NAME", "gov_cloud")

    llm_api_base: str = os.getenv("LLM_API_BASE", "")
    llm_api_key: str = os.getenv("LLM_API_KEY", "")
    llm_model_name: str = os.getenv("LLM_MODEL_NAME", "")


settings = Settings()


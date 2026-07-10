import os
from dataclasses import dataclass

from dotenv import load_dotenv

load_dotenv()


@dataclass(frozen=True)
class Settings:
    db_server: str
    db_name: str
    db_driver: str
    groq_api_key: str


def get_settings() -> Settings:
    return Settings(
        db_server=os.getenv("DB_SERVER", "(local)"),
        db_name=os.getenv("DB_NAME", "DW_ECOBPM"),
        db_driver=os.getenv("DB_DRIVER", "ODBC Driver 17 for SQL Server"),
        groq_api_key=os.getenv("GROQ_API_KEY", ""),
    )

from dataclasses import dataclass
import os
from dotenv import load_dotenv

load_dotenv()

@dataclass
class Settings:
    timezone: str = os.getenv("APP_TIMEZONE", "Europe/Kyiv")
    start_url: str = os.getenv("AUTORIA_START_URL")
    scrape_time: str = os.getenv("SCRAPE_TIME", "12:00")
    dump_time: str = os.getenv("DUMP_TIME", "12:05")
    max_concurrency: int = int(os.getenv("MAX_CONCURRENCY", "4"))
    database_url: str = os.getenv("DATABASE_URL")

settings = Settings()
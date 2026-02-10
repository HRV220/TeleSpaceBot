import logging
import os

from dotenv import load_dotenv

load_dotenv()

BOT_TOKEN = os.getenv("API_TOKEN")
if not BOT_TOKEN:
    raise ValueError("API_TOKEN not found in .env")

DB_PATH = "bot.db"
TIMEZONE = "Europe/Moscow"
BROADCAST_HOUR = 12
BROADCAST_MINUTE = 0

TOTAL_DAYS = 16
RETARGET_AFTER_DAYS = 2

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)

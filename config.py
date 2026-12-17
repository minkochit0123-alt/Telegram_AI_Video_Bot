import os
from dotenv import load_dotenv

load_dotenv(override=True)

BOT_TOKEN = os.getenv("BOT_TOKEN", "")
FAL_API_KEY = os.getenv("FAL_API_KEY", "")
HF_TOKEN = os.getenv("HF_TOKEN", "")
DATABASE_URL = os.getenv("DATABASE_URL", "")
ADMIN_IDS = [
    6692259957
]

UPLOAD_DIR = "uploads"
OUTPUT_DIR = "outputs"
LOG_DIR = "logs"
MAX_VIDEO_DURATION = 15
VIDEO_FPS = 16

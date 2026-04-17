import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
SARVAM_API_KEY = os.getenv("SARVAM_API_KEY")
CLOUDFLARE_ACCOUNT_ID = os.getenv("CLOUDFLARE_ACCOUNT_ID")
CLOUDFLARE_API_TOKEN = os.getenv("CLOUDFLARE_API_TOKEN")

# File Paths
FALLBACK_SHAYARI_PATH = "fallback_shayari.json"
OUTPUT_DIR = "output_videos"
LOGS_DIR = "logs"
ASSETS_DIR = "assets"
DEFAULT_IMAGE_PATH = os.path.join(ASSETS_DIR, "default_image.png")
BACKGROUND_MUSIC_PATH = os.path.join(ASSETS_DIR, "background_music.mp3")
FONT_PATH = os.path.join(ASSETS_DIR, "font.ttf")

CLIENT_SECRET_FILE = "client_secret.json"

# Settings
VIDEO_WIDTH = 1080
VIDEO_HEIGHT = 1920
FPS = 30

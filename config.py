# config.py

import os
from pathlib import Path
from dotenv import load_dotenv

# ==========================================================
# Load Environment Variables
# ==========================================================

BASE_DIR = Path(__file__).resolve().parent

ENV_FILE = BASE_DIR / ".env"

if ENV_FILE.exists():
    load_dotenv(ENV_FILE)

# ==========================================================
# Telegram Bot
# ==========================================================

BOT_TOKEN = os.getenv("BOT_TOKEN", "")

BOT_NAME = os.getenv("BOT_NAME", "CPM Account Bot")

BOT_USERNAME = os.getenv("BOT_USERNAME", "")

OWNER_ID = int(os.getenv("OWNER_ID", "0"))

# ==========================================================
# Database
# ==========================================================

DATABASE_NAME = os.getenv(
    "DATABASE_NAME",
    "data/bot.db"
)

# ==========================================================
# Security
# ==========================================================

PASSWORD_HASH_ROUNDS = 12

OTP_LENGTH = 6

OTP_EXPIRE_MINUTES = 5

SESSION_TIMEOUT_MINUTES = 60 * 24 * 30

RESERVATION_TIMEOUT_MINUTES = 5

MAX_LOGIN_ATTEMPTS = 5

LOGIN_RATE_SECONDS = 10

CALLBACK_RATE_SECONDS = 2

SPAM_LIMIT = 10

SPAM_INTERVAL = 30

# ==========================================================
# Daily Order Limit
# ==========================================================

DAILY_ORDER_LIMIT = 3

# ==========================================================
# Admin
# ==========================================================

ADMIN_PASSWORD = os.getenv(
    "ADMIN_PASSWORD",
    "21210"
)

# ==========================================================
# Support
# ==========================================================

SUPPORT_USERNAME = os.getenv(
    "SUPPORT_USERNAME",
    "@Cleesmart"
)

SUPPORT_WHATSAPP = os.getenv(
    "SUPPORT_WHATSAPP",
    ""
)

# ==========================================================
# Backup
# ==========================================================

BACKUP_FOLDER = "backups"

EXPORT_FOLDER = "exports"

LOG_FOLDER = "logs"

# ==========================================================
# Themes
# ==========================================================

DEFAULT_THEME = "default"

AVAILABLE_THEMES = [
    "default",
    "summer",
    "halloween",
    "christmas",
    "valentine",
    "new_year",
    "birthday",
]

# ==========================================================
# Notifications
# ==========================================================

ENABLE_ANNOUNCEMENTS = True

ENABLE_UPDATE_NOTIFICATIONS = True

ENABLE_RESTOCK_NOTIFICATIONS = True

# ==========================================================
# Logging
# ==========================================================

LOG_LEVEL = "INFO"

LOG_FILE = "logs/bot.log"

# ==========================================================
# Welcome Banner
# ==========================================================

WELCOME_TITLE = "Welcome to CPM Mod"

WELCOME_SUBTITLE = "Fast • Secure • Easy"

WELCOME_TEXT = (
    "Continue by choosing an option."
)

# ==========================================================
# Referral
# ==========================================================

REFERRAL_REWARD = 1

REFERRAL_PREFIX = "CPM"

# ==========================================================
# Custom ID
# ==========================================================

CUSTOM_ID_PREFIX = "CPM"

CUSTOM_ID_START = 100001

# ==========================================================
# Maintenance
# ==========================================================

MAINTENANCE_ENABLED = False

MAINTENANCE_MESSAGE = (
    "🚧 The bot is currently under maintenance.\n\n"
    "Please check back later."
)

# ==========================================================
# File Upload Limits
# ==========================================================

MAX_DOCUMENT_SIZE = 20 * 1024 * 1024

MAX_PHOTO_SIZE = 10 * 1024 * 1024

# ==========================================================
# Time Format
# ==========================================================

TIMEZONE = "Africa/Lagos"

DATE_FORMAT = "%d-%m-%Y"

TIME_FORMAT = "%H:%M:%S"

DATETIME_FORMAT = "%d-%m-%Y %H:%M:%S"
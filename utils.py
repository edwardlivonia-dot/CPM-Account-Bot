# utils.py

from datetime import datetime, timedelta
import re
import secrets
import string
import random


# ==========================================================
# DATE & TIME
# ==========================================================

def now():
    return datetime.now()


def now_string():
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def today():
    return datetime.now().strftime("%Y-%m-%d")


def add_minutes(minutes):
    return (
        datetime.now() +
        timedelta(minutes=minutes)
    ).strftime("%Y-%m-%d %H:%M:%S")


# ==========================================================
# EMAIL
# ==========================================================

EMAIL_REGEX = re.compile(
    r"^[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}$"
)


def valid_email(email):

    return bool(
        EMAIL_REGEX.match(email)
    )


# ==========================================================
# PASSWORD
# ==========================================================

def strong_password(password):

    if len(password) < 6:
        return False

    return True


# ==========================================================
# RANDOM
# ==========================================================

def random_code(length=6):

    return "".join(
        random.choice(string.digits)
        for _ in range(length)
    )


def random_token():

    return secrets.token_hex(32)


def random_string(length=12):

    chars = (
        string.ascii_letters +
        string.digits
    )

    return "".join(
        random.choice(chars)
        for _ in range(length)
    )


# ==========================================================
# TEXT
# ==========================================================

def escape(text):

    if text is None:
        return ""

    return (
        str(text)
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )


def shorten(text, length=50):

    if text is None:
        return ""

    if len(text) <= length:
        return text

    return text[:length] + "..."


# ==========================================================
# STATUS
# ==========================================================

def vip_text(vip):

    return "⭐ VIP" if vip else "Normal"


def bool_text(value):

    return "Enabled" if value else "Disabled"


# ==========================================================
# FILE SIZE
# ==========================================================

def readable_size(size):

    units = [
        "B",
        "KB",
        "MB",
        "GB"
    ]

    value = float(size)

    for unit in units:

        if value < 1024:
            return f"{value:.2f} {unit}"

        value /= 1024

    return f"{value:.2f} TB"


# ==========================================================
# CLAIM LIMIT
# ==========================================================

def limit_message(current, maximum):

    return (
        "🚫 Daily Order Limit Reached\n\n"
        f"📊 Orders Used Today:\n"
        f"{current} / {maximum}"
    )


# ==========================================================
# LOG STATUS
# ==========================================================

AVAILABLE = "available"
RESERVED = "reserved"
SOLD = "sold"
FAILED = "failed"
ARCHIVED = "archived"


# ==========================================================
# USER STATUS
# ==========================================================

ACTIVE = 1
DISABLED = 0


# ==========================================================
# THEMES
# ==========================================================

THEMES = [
    "default",
    "summer",
    "halloween",
    "christmas",
    "valentine",
    "new_year",
    "birthday",
]


# ==========================================================
# MENU HELPERS
# ==========================================================

MAIN_MENU = "back_main"

ADMIN_MENU = "admin_menu"
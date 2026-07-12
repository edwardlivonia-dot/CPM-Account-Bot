# security.py

import bcrypt
import secrets
import random
import string

from database import Database
from config import (
    PASSWORD_HASH_ROUNDS,
    CUSTOM_ID_PREFIX,
    CUSTOM_ID_START,
)

# ==========================================================
# PASSWORD HASHING
# ==========================================================

def hash_password(password: str) -> str:
    """
    Hash a password using bcrypt.
    """

    salt = bcrypt.gensalt(
        rounds=PASSWORD_HASH_ROUNDS
    )

    hashed = bcrypt.hashpw(
        password.encode(),
        salt
    )

    return hashed.decode()


# ==========================================================
# VERIFY PASSWORD
# ==========================================================

def verify_password(password: str, hashed: str) -> bool:
    """
    Verify a bcrypt password.
    """

    return bcrypt.checkpw(
        password.encode(),
        hashed.encode()
    )


# ==========================================================
# GENERATE CUSTOM USER ID
# Example:
# CPM100001
# CPM100002
# ==========================================================

def generate_custom_id(db: Database):

    with db.connect() as conn:

        cur = conn.cursor()

        cur.execute(
            """
            SELECT custom_id
            FROM users
            ORDER BY id DESC
            LIMIT 1
            """
        )

        row = cur.fetchone()

        if row is None:
            return f"{CUSTOM_ID_PREFIX}{CUSTOM_ID_START}"

        number = int(
            row["custom_id"].replace(
                CUSTOM_ID_PREFIX,
                ""
            )
        )

        number += 1

        return f"{CUSTOM_ID_PREFIX}{number}"


# ==========================================================
# OTP
# ==========================================================

def generate_otp():

    return "".join(
        random.choice(string.digits)
        for _ in range(6)
    )


# ==========================================================
# SESSION TOKEN
# ==========================================================

def generate_session_token():

    return secrets.token_hex(32)


# ==========================================================
# RESERVATION TOKEN
# ==========================================================

def generate_reservation_token():

    return secrets.token_urlsafe(24)


# ==========================================================
# RANDOM LOG ID
# Example:
# LOG-AB72K91Q
# ==========================================================

def generate_log_id():

    letters = string.ascii_uppercase
    numbers = string.digits

    value = "".join(
        random.choice(
            letters + numbers
        )
        for _ in range(8)
    )

    return f"LOG-{value}"


# ==========================================================
# ADMIN OTP
# ==========================================================

def generate_admin_otp():

    return generate_otp()


# ==========================================================
# RANDOM PASSWORD
# ==========================================================

def generate_random_password(length=10):

    chars = (
        string.ascii_letters +
        string.digits
    )

    return "".join(
        random.choice(chars)
        for _ in range(length)
    )


# ==========================================================
# EMAIL VERIFICATION CODE
# ==========================================================

def generate_email_code():

    return "".join(
        random.choice(string.digits)
        for _ in range(6)
    )


# ==========================================================
# CALLBACK TOKEN
# ==========================================================

def generate_callback_token():

    return secrets.token_hex(16)
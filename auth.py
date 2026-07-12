# auth.py (Part 1)

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Update,
)

from telegram.ext import (
    ContextTypes,
    ConversationHandler,
)

from database import Database
from security import (
    hash_password,
    verify_password,
    generate_custom_id,
)

db = Database()

REGISTER_EMAIL = 1
REGISTER_PASSWORD = 2

LOGIN_EMAIL = 3
LOGIN_PASSWORD = 4

FORGOT_PASSWORD = 5


# --------------------------------------------------------
# START
# --------------------------------------------------------

async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [
        [
            InlineKeyboardButton(
                "📝 Create Account",
                callback_data="create_account"
            )
        ],
        [
            InlineKeyboardButton(
                "🔑 Log In",
                callback_data="login"
            )
        ],
        [
            InlineKeyboardButton(
                "🔒 Forgot Password",
                callback_data="forgot_password"
            )
        ]
    ]

    text = (
        "🎮 <b>Welcome to CPM Mod</b>\n\n"
        "Fast • Secure • Easy\n\n"
        "Continue by choosing an option."
    )

    markup = InlineKeyboardMarkup(keyboard)

    if update.message:
        await update.message.reply_text(
            text,
            parse_mode="HTML",
            reply_markup=markup
        )
    else:
        await update.callback_query.edit_message_text(
            text,
            parse_mode="HTML",
            reply_markup=markup
        )


# --------------------------------------------------------
# CREATE ACCOUNT
# --------------------------------------------------------

async def register_email(update: Update, context: ContextTypes.DEFAULT_TYPE):

    email = update.message.text.strip().lower()

    with db.connect() as conn:

        cur = conn.cursor()

        cur.execute(
            "SELECT id FROM users WHERE email=?",
            (email,)
        )

        if cur.fetchone():

            await update.message.reply_text(
                "❌ Email already exists.\n"
                "Please enter another email."
            )

            return REGISTER_EMAIL

    context.user_data["email"] = email

    await update.message.reply_text(
        "🔑 Enter your password."
    )

    return REGISTER_PASSWORD


# --------------------------------------------------------
# PASSWORD
# --------------------------------------------------------

async def register_password(update: Update, context: ContextTypes.DEFAULT_TYPE):

    password = update.message.text.strip()

    hashed = hash_password(password)

    custom_id = generate_custom_id(db)

    with db.connect() as conn:

        conn.execute(
            """
            INSERT INTO users(

                telegram_id,
                custom_id,
                username,
                first_name,
                email,
                password,
                date_joined

            )

            VALUES(?,?,?,?,?,?,datetime('now'))
            """,

            (

                update.effective_user.id,
                custom_id,
                update.effective_user.username,
                update.effective_user.first_name,
                context.user_data["email"],
                hashed

            )

        )

    keyboard = InlineKeyboardMarkup(
        [

            [

                InlineKeyboardButton(
                    "✅ I Agree",
                    callback_data="accept_terms"
                )

            ]

        ]
    )

    await update.message.reply_text(

        "Please read and accept the Terms of Service.",

        reply_markup=keyboard

    )

    return ConversationHandler.END


# --------------------------------------------------------
# TERMS
# --------------------------------------------------------

async def terms_accept(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    with db.connect() as conn:

        conn.execute(

            """
            UPDATE users

            SET tos_accepted=1

            WHERE telegram_id=?
            """,

            (

                query.from_user.id,

            )

        )

        cur = conn.execute(

            """
            SELECT custom_id

            FROM users

            WHERE telegram_id=?
            """,

            (

                query.from_user.id,

            )

        )

        user = cur.fetchone()

    await query.edit_message_text(

        f"✅ Account created successfully.\n\n"
        f"Welcome, {user['custom_id']}"

    )

    from user import main_menu

    await main_menu(query, context)

# auth.py (Part 2)

from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
import secrets
import datetime

from database import Database
from security import (
    verify_password,
    hash_password,
)

db = Database()


# --------------------------------------------------------
# LOGIN
# --------------------------------------------------------

async def login_email(update: Update, context: ContextTypes.DEFAULT_TYPE):

    email = update.message.text.strip().lower()

    context.user_data["login_email"] = email

    await update.message.reply_text(
        "🔑 Enter your password."
    )

    return LOGIN_PASSWORD


# --------------------------------------------------------
# LOGIN PASSWORD
# --------------------------------------------------------

async def login_password(update: Update, context: ContextTypes.DEFAULT_TYPE):

    password = update.message.text.strip()

    email = context.user_data["login_email"]

    with db.connect() as conn:

        cur = conn.cursor()

        cur.execute(
            """
            SELECT *
            FROM users
            WHERE email=?
            """,
            (email,)
        )

        user = cur.fetchone()

        if user is None:

            await update.message.reply_text(
                "❌ Invalid email or password.\n\nPlease try again."
            )

            return ConversationHandler.END

        if not verify_password(password, user["password"]):

            await update.message.reply_text(
                "❌ Invalid email or password.\n\nPlease try again."
            )

            return ConversationHandler.END

        conn.execute(
            """
            UPDATE users
            SET
                previous_login = last_login,
                last_login = datetime('now'),
                login_count = login_count + 1
            WHERE telegram_id = ?
            """,
            (update.effective_user.id,)
        )

        token = secrets.token_hex(32)

        conn.execute(
            """
            INSERT INTO user_sessions(
                user_id,
                session_token,
                login_time,
                last_activity,
                active
            )
            VALUES(
                ?, ?, datetime('now'), datetime('now'), 1
            )
            """,
            (
                user["id"],
                token
            )
        )

    await update.message.reply_text("🔄 Loading Profile...")
    await update.message.reply_text("📦 Loading Data...")
    await update.message.reply_text("✅ Ready!")

    await update.message.reply_text(
        f"Welcome back, {user['custom_id']}"
    )

    from user import main_menu

    await main_menu(update, context)

    return ConversationHandler.END


# --------------------------------------------------------
# FORGOT PASSWORD
# --------------------------------------------------------

async def forgot_password(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = (
        "🔒 Password Recovery\n\n"
        "Choose a recovery method:\n\n"
        "1️⃣ Email Verification\n"
        "2️⃣ Telegram Verification\n"
        "3️⃣ Admin Recovery"
    )

    await update.callback_query.answer()

    await update.callback_query.edit_message_text(text)


# --------------------------------------------------------
# LOGOUT
# --------------------------------------------------------

async def logout(update: Update, context: ContextTypes.DEFAULT_TYPE):

    keyboard = [
        [
            InlineKeyboardButton(
                "✅ Yes, Log Out",
                callback_data="logout_yes"
            )
        ],
        [
            InlineKeyboardButton(
                "❌ Cancel",
                callback_data="logout_cancel"
            )
        ]
    ]

    await update.callback_query.edit_message_text(
        "Are you sure you want to log out?",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )


# --------------------------------------------------------
# CONFIRM LOGOUT
# --------------------------------------------------------

async def confirm_logout(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.answer()

    with db.connect() as conn:

        conn.execute(
            """
            UPDATE user_sessions
            SET active = 0
            WHERE user_id = (
                SELECT id
                FROM users
                WHERE telegram_id = ?
            )
            """,
            (query.from_user.id,)
        )

    await query.edit_message_text(
        "✅ You have been logged out successfully."
    )

    return ConversationHandler.END

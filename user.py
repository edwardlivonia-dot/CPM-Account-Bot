# user.py (Part 1)

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from telegram.ext import ContextTypes

from database import Database

db = Database()


# ==========================================================
# MAIN MENU
# ==========================================================

async def main_menu(update, context):

    keyboard = [

        [
            InlineKeyboardButton(
                "📂 CPM Accounts",
                callback_data="accounts"
            )
        ],

        [
            InlineKeyboardButton(
                "👤 My Profile",
                callback_data="profile"
            ),

            InlineKeyboardButton(
                "⭐ Favorites",
                callback_data="favorites"
            )
        ],

        [
            InlineKeyboardButton(
                "🎲 Random Account",
                callback_data="random_account"
            )
        ],

        [
            InlineKeyboardButton(
                "🆕 What's New",
                callback_data="whats_new"
            )
        ],

        [
            InlineKeyboardButton(
                "📜 Claim History",
                callback_data="claim_history"
            )
        ],

        [
            InlineKeyboardButton(
                "❤️ Leave Feedback",
                callback_data="feedback"
            )
        ],

        [
            InlineKeyboardButton(
                "📦 Request Category",
                callback_data="request_category"
            )
        ],

        [
            InlineKeyboardButton(
                "📨 Inbox",
                callback_data="inbox"
            )
        ],

        [
            InlineKeyboardButton(
                "✏ Edit Profile",
                callback_data="edit_profile"
            )
        ],

        [
            InlineKeyboardButton(
                "🔔 Notification Settings",
                callback_data="notifications"
            )
        ],

        [
            InlineKeyboardButton(
                "📄 Terms & Rules",
                callback_data="terms"
            )
        ],

        [
            InlineKeyboardButton(
                "🔒 Privacy Policy",
                callback_data="privacy"
            )
        ],

        [
            InlineKeyboardButton(
                "⚠ Report Issues",
                callback_data="report_issue"
            )
        ],

        [
            InlineKeyboardButton(
                "💬 Support",
                callback_data="support"
            )
        ],

        [
            InlineKeyboardButton(
                "🚪 Log Out",
                callback_data="logout"
            )
        ]

    ]

    markup = InlineKeyboardMarkup(keyboard)

    text = (
        "📢 <b>Announcements</b>\n"
        "No new announcements.\n\n"
        "Welcome to CPM Account Bot."
    )

    if isinstance(update, Update):

        if update.message:

            await update.message.reply_text(
                text,
                parse_mode="HTML",
                reply_markup=markup
            )

        elif update.callback_query:

            await update.callback_query.message.reply_text(
                text,
                parse_mode="HTML",
                reply_markup=markup
           

# user.py (Part 2)

from telegram import (
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Update,
)

from telegram.ext import ContextTypes

from database import Database
from config import SUPPORT_USERNAME, SUPPORT_WHATSAPP

db = Database()


# ==========================================================
# MY PROFILE
# ==========================================================

async def my_profile(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    with db.connect() as conn:

        user = conn.execute(
            """
            SELECT *
            FROM users
            WHERE telegram_id=?
            """,
            (query.from_user.id,)
        ).fetchone()

        claims = conn.execute(
            """
            SELECT COUNT(*) total
            FROM claim_history
            WHERE user_id=?
            """,
            (user["id"],)
        ).fetchone()["total"]

        success = conn.execute(
            """
            SELECT COUNT(*) total
            FROM claim_history
            WHERE user_id=?
            AND status='Success'
            """,
            (user["id"],)
        ).fetchone()["total"]

        failed = conn.execute(
            """
            SELECT COUNT(*) total
            FROM claim_history
            WHERE user_id=?
            AND status='Failed'
            """,
            (user["id"],
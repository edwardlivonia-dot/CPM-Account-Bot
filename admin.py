# admin.py (Part 1)

import secrets
from datetime import datetime, timedelta

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from telegram.ext import (
    ContextTypes,
    ConversationHandler,
)

from database import Database
from config import (
    ADMIN_PASSWORD,
    OWNER_ID,
)

db = Database()

ADMIN_PASSWORD_STATE = 100
ADMIN_OTP_STATE = 101


# ==========================================================
# /admincleesmart
# ==========================================================

async def admin_command(update: Update, context: ContextTypes.DEFAULT_TYPE):

    telegram_id = update.effective_user.id

    with db.connect() as conn:

        admin = conn.execute(
            """
            SELECT *
            FROM admins
            WHERE telegram_id=?
            AND active=1
            """,
            (telegram_id,)
        ).fetchone()

        if admin is None:

            conn.execute(
                """
                INSERT INTO admin_activity_logs(
                    admin_id,
                    activity,
                    created_at
                )
                VALUES(
                    ?,
                    ?,
                    datetime('now')
                )
                """,
                (
                    telegram_id,
                    "Unauthorized admin access attempt"
                )
            )

            await update.message.reply_text(
                "🚫 Access Denied\n\n"
                "You are not authorized to access the Admin Panel.\n\n"
                "If you believe this is an error, please contact the bot owner."
            )

            return ConversationHandler.END

    await update.message.reply_text(
        "🔐 Enter admin password."
    )

    return ADMIN_PASSWORD_STATE


# ==========================================================
# VERIFY PASSWORD
# ==========================================================

async def verify_admin_password(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    password = update.message.text.strip()

    if password != ADMIN_PASSWORD:

        await update.message.reply_text(
            "❌ Invalid password."
        )

        return ConversationHandler.END

    otp = str(secrets.randbelow(900000) + 100000)

    expires = (
        datetime.now() +
        timedelta(minutes=5)
    ).strftime("%Y-%m-%d %H:%M:%S")

    with db.connect() as conn:

        conn.execute(
            """
            INSERT INTO admin_verification_codes(

                telegram_id,
                code,
                expires_at,
                used,
                created_at

            )

            VALUES(

                ?,?,?,0,
                datetime('now')

            )
            """,
            (
                update.effective_user.id,
                otp,
                expires
            )
        )

    await context.bot.send_message(
        OWNER_ID,
        f"🔐 Admin Login OTP\n\n{otp}"
    )

    await update.message.reply_text(
        "🔐 Enter the verification code."
    )

    return ADMIN_OTP_STATE


# ==========================================================
# VERIFY OTP
# ==========================================================

async def verify_admin_otp(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    otp = update.message.text.strip()

    with db.connect() as conn:

        row = conn.execute(
            """
            SELECT *
            FROM admin_verification_codes
            WHERE telegram_id=?
            AND code=?
            AND used=0
            ORDER BY id DESC
            LIMIT 1
            """,
            (
                update.effective_user.id,
                otp
            )
        ).fetchone()

        if row is None:

            await update.message.reply_text(
                "❌ Invalid verification code."
            )

            return ConversationHandler.END

        conn.execute(
            """
            UPDATE admin_verification_codes
            SET used=1
            WHERE id=?
            """,
            (row["id"],)
        )

    await admin_menu(update, context)

    return ConversationHandler.END


# ==========================================================
# ADMIN MENU
# ==========================================================

async def admin_menu(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE
):

    keyboard = [

        [
            InlineKeyboardButton(
                "📊 Dashboard",
                callback_data="admin_dashboard"
            )
        ],

        [
            InlineKeyboardButton(
                "📤 Upload Logs",
                callback_data="upload_logs"
            ),

            InlineKeyboardButton(
                "📦 Remaining Stock",
                callback_data="remaining_stock"
            )
        ],

        [
            InlineKeyboardButton(
                "👥 Users",
                callback_data="users"
            ),

            InlineKeyboardButton(
                "📈 Statistics",
                callback_data="statistics"
            )
        ],

        [
            InlineKeyboardButton(
                "📢 Announcement",
                callback_data="announcement"
            ),

            InlineKeyboardButton(
                "🆕 What's New",
                callback_data="whats_new_admin"
            )
        ],

        [
            InlineKeyboardButton(
                "⚙ Settings",
                callback_data="settings"
            )
        ],

        [
            InlineKeyboardButton(
                "🚪 Logout",
                callback_data="admin_logout"
            )
        ]

    ]

    await update.message.reply_text(
        "👑 Admin Panel",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )
# admin.py (Part 2)

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from telegram.ext import ContextTypes

from database import Database

db = Database()


# ==========================================================
# DASHBOARD
# ==========================================================

async def dashboard(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    with db.connect() as conn:

        users = conn.execute(
            "SELECT COUNT(*) total FROM users"
        ).fetchone()["total"]

        available = conn.execute(
            """
            SELECT COUNT(*) total
            FROM account_logs
            WHERE status='available'
            """
        ).fetchone()["total"]

        sold = conn.execute(
            """
            SELECT COUNT(*) total
            FROM sold_logs
            """
        ).fetchone()["total"]

        failed = conn.execute(
            """
            SELECT COUNT(*) total
            FROM failed_logs
            """
        ).fetchone()["total"]

        complaints = conn.execute(
            """
            SELECT COUNT(*) total
            FROM complaints
            """
        ).fetchone()["total"]

        online = conn.execute(
            """
            SELECT COUNT(*) total
            FROM user_sessions
            WHERE active=1
            """
        ).fetchone()["total"]

    text = f"""
📊 <b>Live Dashboard</b>

🟢 Online Users: {online}

👥 Total Users: {users}

📦 Available Logs: {available}

✅ Sold Logs: {sold}

❌ Failed Logs: {failed}

📩 Complaints: {complaints}
"""

    keyboard = InlineKeyboardMarkup([

        [

            InlineKeyboardButton(
                "🔄 Refresh",
                callback_data="admin_dashboard"
            )

        ],

        [

            InlineKeyboardButton(
                "⬅ Back",
                callback_data="admin_menu"
            )

        ]

    ])

    await query.edit_message_text(
        text,
        parse_mode="HTML",
        reply_markup=keyboard
    )


# ==========================================================
# REMAINING STOCK
# ==========================================================

async def remaining_stock(update, context):

    query = update.callback_query

    with db.connect() as conn:

        rows = conn.execute(
            """
            SELECT
                category,
                COUNT(*) total
            FROM account_logs
            WHERE status='available'
            GROUP BY category
            """
        ).fetchall()

    if not rows:

        text = "No available stock."

    else:

        text = "📦 <b>Remaining Stock</b>\n\n"

        for row in rows:

            text += (
                f"{row['category']}\n"
                f"Available: {row['total']}\n\n"
            )

    await query.edit_message_text(
        text,
        parse_mode="HTML"
    )


# ==========================================================
# USERS
# ==========================================================

async def all_users(update, context):

    query = update.callback_query

    with db.connect() as conn:

        rows = conn.execute(
            """
            SELECT
                custom_id,
                first_name,
                email
            FROM users
            ORDER BY id DESC
            LIMIT 30
            """
        ).fetchall()

    text = "👥 <b>Latest Users</b>\n\n"

    for user in rows:

        text += (
            f"{user['custom_id']}\n"
            f"{user['first_name']}\n"
            f"{user['email']}\n\n"
        )

    await query.edit_message_text(
        text,
        parse_mode="HTML"
    )


# ==========================================================
# ADMIN LOGOUT
# ==========================================================

async def admin_logout(update, context):

    query = update.callback_query

    await query.edit_message_text(
        "✅ You have logged out of the Admin Panel."
    )

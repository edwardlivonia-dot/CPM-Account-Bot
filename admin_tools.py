# admin_tools.py (Part 1)

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from telegram.ext import ContextTypes

from database import Database

db = Database()


# ==========================================================
# UPLOAD LOGS
# ==========================================================

async def upload_logs(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    text = (
        "📤 Upload Account Logs\n\n"
        "Format:\n\n"
        "Category|Email|Password\n\n"
        "Example:\n"
        "Max Money + 500K Coins|user@gmail.com|password123\n\n"
        "Send one account per line."
    )

    await query.edit_message_text(text)


# ==========================================================
# SAVE UPLOADED LOGS
# ==========================================================

async def save_uploaded_logs(update: Update, context: ContextTypes.DEFAULT_TYPE):

    text = update.message.text.strip()

    lines = text.splitlines()

    success = 0
    failed = 0

    with db.connect() as conn:

        for line in lines:

            try:

                category, email, password = line.split("|")

                conn.execute(
                    """
                    INSERT INTO account_logs(

                        log_id,
                        category,
                        description,
                        email,
                        password,
                        status,
                        uploaded_by,
                        upload_date

                    )

                    VALUES(

                        hex(randomblob(8)),
                        ?,
                        '',
                        ?,
                        ?,
                        'available',
                        ?,
                        datetime('now')

                    )
                    """,
                    (
                        category.strip(),
                        email.strip(),
                        password.strip(),
                        update.effective_user.id
                    )
                )

                success += 1

            except Exception:

                failed += 1

    await update.message.reply_text(
        f"✅ Uploaded: {success}\n"
        f"❌ Failed: {failed}"
    )


# ==========================================================
# ANNOUNCEMENT
# ==========================================================

async def announcement(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.edit_message_text(
        "📢 Send the announcement text."
    )


# ==========================================================
# SAVE ANNOUNCEMENT
# ==========================================================

async def save_announcement(update: Update, context: ContextTypes.DEFAULT_TYPE):

    message = update.message.text

    with db.connect() as conn:

        conn.execute(
            "UPDATE announcements SET active=0"
        )

        conn.execute(
            """
            INSERT INTO announcements(

                title,
                message,
                created_at,
                active

            )

            VALUES(

                'Announcement',
                ?,
                datetime('now'),
                1

            )
            """,
            (message,)
        )

    await update.message.reply_text(
        "✅ Announcement published."
    )


# ==========================================================
# WHAT'S NEW
# ==========================================================

async def whats_new(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.edit_message_text(
        "🆕 Send the latest update."
    )


# ==========================================================
# SAVE WHAT'S NEW
# ==========================================================

async def save_whats_new(update: Update, context: ContextTypes.DEFAULT_TYPE):

    message = update.message.text

    with db.connect() as conn:

        conn.execute(
            """
            INSERT INTO bot_updates(

                message,
                created_at

            )

            VALUES(

                ?,
                datetime('now')

            )
            """,
            (message,)
        )

    await update.message.reply_text(
        "✅ Update saved successfully."
    )
# admin_tools.py (Part 2)

import csv
import os
import shutil
from datetime import datetime

from telegram import (
    Update,
    InlineKeyboardMarkup,
    InlineKeyboardButton,
)

from telegram.ext import ContextTypes

from database import Database
from config import (
    BACKUP_FOLDER,
    EXPORT_FOLDER,
)

db = Database()

os.makedirs(BACKUP_FOLDER, exist_ok=True)
os.makedirs(EXPORT_FOLDER, exist_ok=True)


# ==========================================================
# EXPORT USERS
# ==========================================================

async def export_users(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    filename = os.path.join(
        EXPORT_FOLDER,
        f"users_{datetime.now().strftime('%Y%m%d_%H%M%S')}.csv"
    )

    with db.connect() as conn:

        rows = conn.execute(
            "SELECT * FROM users"
        ).fetchall()

    with open(filename, "w", newline="", encoding="utf-8") as file:

        writer = csv.writer(file)

        writer.writerow(rows[0].keys() if rows else [])

        for row in rows:
            writer.writerow(list(row))

    await context.bot.send_document(
        chat_id=query.message.chat.id,
        document=open(filename, "rb"),
        caption="📄 Users Export"
    )


# ==========================================================
# EXPORT SOLD LOGS
# ==========================================================

async def export_sold_logs(update, context):

    query = update.callback_query

    filename = os.path.join(
        EXPORT_FOLDER,
        "sold_logs.csv"
    )

    with db.connect() as conn:

        rows = conn.execute(
            "SELECT * FROM sold_logs"
        ).fetchall()

    with open(filename, "w", newline="", encoding="utf-8") as f:

        writer = csv.writer(f)

        writer.writerow(rows[0].keys() if rows else [])

        for row in rows:
            writer.writerow(list(row))

    await context.bot.send_document(
        chat_id=query.message.chat.id,
        document=open(filename, "rb"),
        caption="✅ Sold Logs"
    )


# ==========================================================
# BACKUP DATABASE
# ==========================================================

async def backup_database(update, context):

    query = update.callback_query

    filename = os.path.join(
        BACKUP_FOLDER,
        f"backup_{datetime.now().strftime('%Y%m%d_%H%M%S')}.db"
    )

    shutil.copy2(
        db.db_path,
        filename
    )

    with db.connect() as conn:

        conn.execute(
            """
            INSERT INTO backups(
                filename,
                backup_type,
                created_at
            )
            VALUES(
                ?,
                'manual',
                datetime('now')
            )
            """,
            (filename,)
        )

    await context.bot.send_document(
        chat_id=query.message.chat.id,
        document=open(filename, "rb"),
        caption="💾 Database Backup"
    )


# ==========================================================
# RESTORE DATABASE
# ==========================================================

async def restore_database(update, context):

    await update.callback_query.edit_message_text(
        "📂 Send the backup (.db) file to restore."
    )


# ==========================================================
# SETTINGS
# ==========================================================

async def settings(update, context):

    query = update.callback_query

    keyboard = [

        [

            InlineKeyboardButton(
                "🎨 Themes",
                callback_data="themes"
            )

        ],

        [

            InlineKeyboardButton(
                "🛠 Maintenance",
                callback_data="maintenance"
            )

        ],

        [

            InlineKeyboardButton(
                "📞 Support Link",
                callback_data="support_link"
            )

        ],

        [

            InlineKeyboardButton(
                "⬅ Back",
                callback_data="admin_menu"
            )

        ]

    ]

    await query.edit_message_text(
        "⚙ Settings",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )



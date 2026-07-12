# accounts.py (Part 1)

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from telegram.ext import ContextTypes

from database import Database

db = Database()


# ==========================================================
# CPM ACCOUNT MENU
# ==========================================================

async def accounts_menu(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    keyboard = [

        [
            InlineKeyboardButton(
                "💰 Max Money + 500K Coins",
                callback_data="cat_500k"
            )
        ],

        [
            InlineKeyboardButton(
                "💰 Max Money + 30K Coins",
                callback_data="cat_30k"
            )
        ],

        [
            InlineKeyboardButton(
                "🚗 Rare Cars",
                callback_data="cat_rare"
            )
        ],

        [
            InlineKeyboardButton(
                "🏎 All Cars + Max Money",
                callback_data="cat_allcars"
            )
        ],

        [
            InlineKeyboardButton(
                "📦 STOCK434",
                callback_data="cat_stock434"
            )
        ],

        [
            InlineKeyboardButton(
                "⭐ Premium Room Banner",
                callback_data="premium_banner"
            )
        ],

        [
            InlineKeyboardButton(
                "👑 All Premium",
                callback_data="premium_all"
            )
        ],

        [
            InlineKeyboardButton(
                "⬅ Back",
                callback_data="back_main"
            )
        ]

    ]

    await query.edit_message_text(

        "📂 <b>CPM Accounts</b>\n\n"
        "Choose a category.",

        parse_mode="HTML",

        reply_markup=InlineKeyboardMarkup(keyboard)

    )


# ==========================================================
# CATEGORY DETAILS
# ==========================================================

async def show_category(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    category: str
):

    query = update.callback_query

    details = {

        "cat_500k":
"""
💰 Max Money + 500K Coins

Money:
50 Million

Coins:
500,000

Platform:
Android & iOS

World Sale:
No
""",

        "cat_30k":
"""
💰 Max Money + 30K Coins

Money:
50 Million

Coins:
30,000

Platform:
Android & iOS

World Sale:
Yes

Password Change:
Allowed

Cars:
None
""",

        "cat_rare":
"""
🚗 Rare Cars

All rare cars unlocked.
""",

        "cat_allcars":
"""
🏎 All Cars + Max Money

Money:
50 Million

Coins:
500,000

World Sale:
No
""",

        "cat_stock434":
"""
📦 STOCK434

Money:
50 Million

Coins:
30,000

World Sale:
Yes
"""

    }

    keyboard = InlineKeyboardMarkup(

        [

            [

                InlineKeyboardButton(
                    "✅ Claim Account",
                    callback_data=f"claim:{category}"
                )

            ],

            [

                InlineKeyboardButton(
                    "⭐ Add Favorite",
                    callback_data=f"fav:{category}"
                )

            ],

            [

                InlineKeyboardButton(
                    "⬅ Back",
                    callback_data="accounts"
                )

            ]

        ]

    )

    await query.edit_message_text(

        details.get(category, "Category"),

        reply_markup=keyboard

    )


# ==========================================================
# PREMIUM
# ==========================================================

async def premium(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query

    await query.edit_message_text(

        "⭐ Premium Accounts\n\n"
        "For Premium Accounts contact:\n\n"
        "@Cleesmart"

    )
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

# accounts.py (Part 3)

from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
)

from telegram.ext import ContextTypes

from database import Database

db = Database()


# ==========================================================
# SUCCESSFUL CLAIM
# ==========================================================

async def claim_success(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    log_id: str
):

    query = update.callback_query

    with db.connect() as conn:

        user = conn.execute(
            """
            SELECT id
            FROM users
            WHERE telegram_id=?
            """,
            (
                query.from_user.id,
            )
        ).fetchone()

        reservation = conn.execute(
            """
            SELECT *
            FROM reservations
            WHERE log_id=?
            ORDER BY id DESC
            LIMIT 1
            """,
            (
                log_id,
            )
        ).fetchone()

        if reservation is None:

            await query.edit_message_text(
                "Reservation not found."
            )

            return

        conn.execute(
            """
            UPDATE account_logs
            SET status='sold'
            WHERE log_id=?
            """,
            (
                log_id,
            )
        )

        conn.execute(
            """
            UPDATE reservations
            SET status='sold'
            WHERE id=?
            """,
            (
                reservation["id"],
            )
        )

        conn.execute(
            """
            INSERT INTO sold_logs(
                log_id,
                user_id,
                sold_date
            )
            VALUES(
                ?,?,
                datetime('now')
            )
            """,
            (
                log_id,
                user["id"]
            )
        )

        conn.execute(
            """
            INSERT INTO claim_history(
                user_id,
                category,
                log_id,
                status,
                claim_date
            )
            VALUES(
                ?,?,?,?,
                datetime('now')
            )
            """,
            (
                user["id"],
                reservation["category"],
                log_id,
                "Success"
            )
        )

    keyboard = InlineKeyboardMarkup([

        [
            InlineKeyboardButton(
                "⭐ Rate this Account",
                callback_data=f"rate:{log_id}"
            )
        ],

        [
            InlineKeyboardButton(
                "🚩 Report Bad Account",
                callback_data=f"bad:{log_id}"
            )
        ],

        [
            InlineKeyboardButton(
                "🏠 Main Menu",
                callback_data="back_main"
            )
        ]

    ])

    await query.edit_message_text(
        "✅ Thank you for trusting us.\n\n"
        "Your account has been marked as successful.",
        reply_markup=keyboard
    )


# ==========================================================
# FAILED CLAIM
# ==========================================================

async def claim_failed(
    update: Update,
    context: ContextTypes.DEFAULT_TYPE,
    log_id: str
):

    query = update.callback_query

    with db.connect() as conn:

        reservation = conn.execute(
            """
            SELECT *
            FROM reservations
            WHERE log_id=?
            ORDER BY id DESC
            LIMIT 1
            """,
            (
                log_id,
            )
        ).fetchone()

        if reservation is None:

            await query.edit_message_text(
                "Reservation not found."
            )

            return

        conn.execute(
            """
            UPDATE account_logs
            SET status='failed'
            WHERE log_id=?
            """,
            (
                log_id,
            )
        )

        conn.execute(
            """
            UPDATE reservations
            SET status='failed'
            WHERE id=?
            """,
            (
                reservation["id"],
            )
        )

        conn.execute(
            """
            INSERT INTO failed_logs(
                log_id,
                user_id,
                reason,
                failed_date
            )
            VALUES(
                ?,?,
                'User Reported',
                datetime('now')
            )
            """,
            (
                log_id,
                reservation["user_id"]
            )
        )

        conn.execute(
            """
            INSERT INTO claim_history(
                user_id,
                category,
                log_id,
                status,
                claim_date
            )
            VALUES(
                ?,?,?,?,
                datetime('now')
            )
            """,
            (
                reservation["user_id"],
                reservation["category"],
                log_id,
                "Failed"
            )
        )

    await query.edit_message_text(
        "❌ The account has been marked as failed.\n\n"
        "A replacement can be issued after administrator review."
    )

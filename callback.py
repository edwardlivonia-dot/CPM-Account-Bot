# callbacks.py

from telegram import Update
from telegram.ext import ContextTypes

from accounts import (
    accounts_menu,
    show_category,
    claim_account,
    claim_success,
    claim_failed,
    premium,
)

from user import main_menu

from admin import (
    dashboard,
    remaining_stock,
    all_users,
    admin_logout,
)

from admin_tools import (
    settings,
    backup_database,
    export_users,
    export_sold_logs,
)


# ==========================================================
# GLOBAL CALLBACK ROUTER
# ==========================================================

async def callback_handler(
        update: Update,
        context: ContextTypes.DEFAULT_TYPE
):

    query = update.callback_query

    data = query.data

    await query.answer()


    # ======================================================
    # MAIN MENU
    # ======================================================

    if data == "back_main":

        await main_menu(
            update,
            context
        )

        return


    # ======================================================
    # ACCOUNTS
    # ======================================================

    if data == "accounts":

        await accounts_menu(
            update,
            context
        )

        return


    categories = {

        "cat_500k":
        "cat_500k",

        "cat_30k":
        "cat_30k",

        "cat_rare":
        "cat_rare",

        "cat_allcars":
        "cat_allcars",

        "cat_stock434":
        "cat_stock434"

    }


    if data in categories:

        await show_category(
            update,
            context,
            categories[data]
        )

        return


    # ======================================================
    # PREMIUM
    # ======================================================

    if data in [
        "premium_banner",
        "premium_all"
    ]:

        await premium(
            update,
            context
        )

        return


    # ======================================================
    # CLAIM
    # ======================================================

    if data.startswith("claim:"):

        category = data.split(":")[1]

        await claim_account(
            update,
            context,
            category
        )

        return


    if data.startswith("success:"):

        log_id = data.split(":")[1]

        await claim_success(
            update,
            context,
            log_id
        )

        return


    if data.startswith("failed:"):

        log_id = data.split(":")[1]

        await claim_failed(
            update,
            context,
            log_id
        )

        return


    # ======================================================
    # ADMIN
    # ======================================================

    if data == "admin_dashboard":

        await dashboard(
            update,
            context
        )

        return


    if data == "remaining_stock":

        await remaining_stock(
            update,
            context
        )

        return


    if data == "users":

        await all_users(
            update,
            context
        )

        return


    if data == "settings":

        await settings(
            update,
            context
        )

        return


    if data == "backup":

        await backup_database(
            update,
            context
        )

        return


    if data == "export_users":

        await export_users(
            update,
            context
        )

        return


    if data == "export_sold":

        await export_sold_logs(
            update,
            context
        )

        return


    if data == "admin_logout":

        await admin_logout(
            update,
            context
        )

        return


    # ======================================================
    # FAVORITES
    # ======================================================

    if data.startswith("fav:"):

        category = data.split(":")[1]

        await add_favorite(
            update,
            context,
            category
        )

        return


    # ======================================================
    # STOCK ALERT
    # ======================================================

    if data.startswith("notify:"):

        category = data.split(":")[1]

        await stock_notify(
            update,
            context,
            category
        )

        return


    await query.edit_message_text(
        "⚠ Unknown action."
    )


# ==========================================================
# FAVORITE HANDLER
# ==========================================================

async def add_favorite(
        update,
        context,
        category
):

    query = update.callback_query

    from database import Database

    db = Database()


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


        exists = conn.execute(
            """
            SELECT id
            FROM favorites
            WHERE user_id=?
            AND category=?
            """,
            (
                user["id"],
                category
            )
        ).fetchone()


        if not exists:

            conn.execute(
                """
                INSERT INTO favorites(
                    user_id,
                    category
                )
                VALUES(?,?)
                """,
                (
                    user["id"],
                    category
                )
            )


    await query.answer(
        "⭐ Added to favorites"
    )


# ==========================================================
# RESTOCK NOTIFY
# ==========================================================

async def stock_notify(
        update,
        context,
        category
):

    query = update.callback_query

    from database import Database

    db = Database()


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


        conn.execute(
            """
            INSERT INTO stock_alerts(
                user_id,
                category,
                created_at
            )
            VALUES(
                ?,
                ?,
                datetime('now')
            )
            """,
            (
                user["id"],
                category
            )
        )


    await query.edit_message_text(
        "🔔 You will be notified when this category is restocked."
    )
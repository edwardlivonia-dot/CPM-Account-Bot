# bot.py (Part 1)

import logging
import os

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ConversationHandler,
    MessageHandler,
    ContextTypes,
    filters,
)

from config import BOT_TOKEN
from database import Database

from auth import (
    start_command,
    register_email,
    register_password,
    login_email,
    login_password,
    forgot_password,
    terms_accept,
    REGISTER_EMAIL,
    REGISTER_PASSWORD,
    LOGIN_EMAIL,
    LOGIN_PASSWORD,
)

from user import (
    main_menu,
    callback_router,
)

logging.basicConfig(
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s",
    level=logging.INFO
)

logger = logging.getLogger("CPM-BOT")


db = Database()
db.initialize()


async def error_handler(update: object, context: ContextTypes.DEFAULT_TYPE):
    logger.exception(context.error)


def build_application():

    application = (
        Application.builder()
        .token(BOT_TOKEN)
        .build()
    )

    register_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(
                start_command,
                pattern="^create_account$"
            )
        ],

        states={

            REGISTER_EMAIL: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    register_email
                )
            ],

            REGISTER_PASSWORD: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    register_password
                )
            ],

        },

        fallbacks=[]
    )

    login_handler = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(
                start_command,
                pattern="^login$"
            )
        ],

        states={

            LOGIN_EMAIL: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    login_email
                )
            ],

            LOGIN_PASSWORD: [
                MessageHandler(
                    filters.TEXT & ~filters.COMMAND,
                    login_password
                )
            ],

        },

        fallbacks=[]
    )

    application.add_handler(
        CommandHandler(
            "start",
            start_command
        )
    )

    application.add_handler(register_handler)

    application.add_handler(login_handler)

    application.add_handler(
        CallbackQueryHandler(
            callback_router
        )
    )

    application.add_error_handler(
        error_handler
    )

    return application


def main():

    logger.info("Starting CPM Account Bot...")

    app = build_application()

    app.run_polling(
        allowed_updates=Update.ALL_TYPES,
        drop_pending_updates=True,
    )


if __name__ == "__main__":
    main()


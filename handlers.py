# handlers.py

from telegram import Update
from telegram.ext import ContextTypes

from callbacks import callback_handler
from auth import (
    login_email,
    login_password,
    forgot_password,
    logout,
    confirm_logout,
)

from accounts import (
    claim_account,
    claim_success,
    claim_failed,
)

from user import main_menu


# ==========================================================
# START COMMAND
# ==========================================================

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):

    from auth import start_registration

    await start_registration(
        update,
        context
    )


# ==========================================================
# CALLBACK HANDLER
# ==========================================================

async def callback(update: Update, context: ContextTypes.DEFAULT_TYPE):

    await callback_handler(
        update,
        context
    )


# ==========================================================
# LOGIN HANDLERS
# ==========================================================

async def process_login_email(update, context):

    return await login_email(
        update,
        context
    )


async def process_login_password(update, context):

    return await login_password(
        update,
        context
    )


# ==========================================================
# LOGOUT
# ==========================================================

async def process_logout(update, context):

    return await logout(
        update,
        context
    )


async def process_logout_confirm(update, context):

    return await confirm_logout(
        update,
        context
    )


# ==========================================================
# CLAIM CALLBACKS
# ==========================================================

async def process_claim(update, context):

    data = update.callback_query.data

    category = data.split(":")[1]

    await claim_account(
        update,
        context,
        category
    )


async def process_success(update, context):

    data = update.callback_query.data

    log_id = data.split(":")[1]

    await claim_success(
        update,
        context,
        log_id
    )


async def process_failed(update, context):

    data = update.callback_query.data

    log_id = data.split(":")[1]

    await claim_failed(
        update,
        context,
        log_id
    )
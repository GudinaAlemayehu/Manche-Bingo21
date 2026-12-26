import os
import sqlite3

from telegram import KeyboardButton, ReplyKeyboardMarkup, Update, WebAppInfo
from telegram.ext import (
    Application,
    CommandHandler,
    ContextTypes,
    MessageHandler,
    filters,
)


MINI_APP_URL = "https://gudinaalemayehu.github.io/Manche-Bingo21/"
DATABASE_FILE = os.getenv("MANCH_BOT_DATABASE", "manche_users.db")


def init_database():
    with sqlite3.connect(DATABASE_FILE) as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS registered_users (
                telegram_id INTEGER PRIMARY KEY,
                username TEXT NOT NULL DEFAULT '',
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                registered_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )


def get_registered_user(telegram_id):
    with sqlite3.connect(DATABASE_FILE) as db:
        db.row_factory = sqlite3.Row
        return db.execute(
            "SELECT * FROM registered_users WHERE telegram_id = ?",
            (telegram_id,),
        ).fetchone()


def save_registered_user(telegram_id, username, name, phone):
    with sqlite3.connect(DATABASE_FILE) as db:
        db.execute(
            """
            INSERT INTO registered_users (telegram_id, username, name, phone)
            VALUES (?, ?, ?, ?)
            ON CONFLICT(telegram_id) DO UPDATE SET
                username = excluded.username,
                name = excluded.name,
                phone = excluded.phone
            """,
            (telegram_id, username, name, phone),
        )


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    profile = get_registered_user(user.id)

    if profile:
        keyboard = [
            [KeyboardButton("Play Manche Bingo", web_app=WebAppInfo(url=MINI_APP_URL))]
        ]
        await update.message.reply_text(
            f"Welcome back, @{profile['username'] or user.first_name}!",
            reply_markup=ReplyKeyboardMarkup(keyboard, resize_keyboard=True),
        )
        return

    keyboard = [[KeyboardButton("Register (Share Contact)", request_contact=True)]]
    await update.message.reply_text(
        "You must register before playing Manche Bingo.\n"
        "Tap the button below to share your contact and create your profile.",
        reply_markup=ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True,
            one_time_keyboard=True,
        ),
    )


async def handle_contact(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    contact = update.message.contact

    if contact.user_id != user.id:
        await update.message.reply_text("Please share your own Telegram contact.")
        return

    save_registered_user(
        telegram_id=user.id,
        username=user.username or "",
        name=f"{user.first_name or ''} {user.last_name or ''}".strip(),
        phone=contact.phone_number,
    )

    keyboard = [
        [KeyboardButton("Play Manche Bingo", web_app=WebAppInfo(url=MINI_APP_URL))]
    ]
    await update.message.reply_text(
        f"Registration complete! Profile created for @{user.username or user.first_name}.",
        reply_markup=ReplyKeyboardMarkup(
            keyboard,
            resize_keyboard=True,
            one_time_keyboard=True,
        ),
    )


def main():
    token = os.getenv("TELEGRAM_BOT_TOKEN")
    if not token:
        raise RuntimeError("Set TELEGRAM_BOT_TOKEN before starting the bot.")

    init_database()
    application = Application.builder().token(token).build()
    application.add_handler(CommandHandler("start", start))
    application.add_handler(MessageHandler(filters.CONTACT, handle_contact))
    application.run_polling()


if __name__ == "__main__":
    main()

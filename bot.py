import json
import os
import random
import string

from telegram import Update
from telegram.ext import (
    Application,
    CommandHandler,
    MessageHandler,
    ContextTypes,
    filters
)

TOKEN = "8953305124:AAGWbWlvLm3LwJYxyZvZoBYIhT9ripzxrvE"
ADMIN_ID = 7436540034

BOT_NAME = "Anonn1iimm_bot"

DB_FILE = "users.json"

waiting_users = {}


def load_users():
    if not os.path.exists(DB_FILE):
        return {}
    with open(DB_FILE, "r", encoding="utf-8") as f:
        return json.load(f)


def save_users(users):
    with open(DB_FILE, "w", encoding="utf-8") as f:
        json.dump(users, f, ensure_ascii=False, indent=2)


def create_code():
    return "".join(
        random.choice(string.ascii_letters + string.digits)
        for _ in range(10)
    )


users = load_users()


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user

    if str(user.id) not in users:
        users[str(user.id)] = create_code()
        save_users(users)

    my_code = users[str(user.id)]

    # Если человек пришёл по чужой ссылке
    if context.args:
        target_code = context.args[0]

        target_id = None

        for uid, code in users.items():
            if code == target_code:
                target_id = uid
                break

        if target_id:
            waiting_users[str(user.id)] = target_id

            await update.message.reply_text(
                "💬 Напиши анонимное сообщение этому человеку:"
            )
            return


    link = f"https://t.me/{BOT_NAME}?start={my_code}"

    await update.message.reply_text(
        f"👋 Привет!\n\n"
        f"💌 Твоя анонимная ссылка:\n\n"
        f"{link}\n\n"
        f"Отправь её друзьям, чтобы получать сообщения."
    )

    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=(
            f"🚀 Новый пользователь:\n\n"
            f"👤 Ник: {user.first_name}\n"
            f"🔗 ЮЗ: @{user.username if user.username else 'Нет юза'}\n"
            f"🆔 ID: {user.id}"
        )
    )


async def message_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    sender = update.effective_user
    text = update.message.text

    sender_id = str(sender.id)

    if sender_id not in waiting_users:
        await update.message.reply_text(
            "❗ Сначала открой ссылку человека."
        )
        return


    receiver_id = waiting_users[sender_id]


    # Сообщение получателю (анонимно)
    await context.bot.send_message(
        chat_id=int(receiver_id),
        text=(
            f"💌 Новое анонимное сообщение:\n\n"
            f"{text}"
        )
    )


    # Копия тебе
    await context.bot.send_message(
        chat_id=ADMIN_ID,
        text=(
            f"📩 Новое сообщение:\n\n"
            f"{text}\n\n"
            f"Отправитель:\n"
            f"👤 Ник: {sender.first_name}\n"
            f"🔗 ЮЗ: @{sender.username if sender.username else 'Нет юза'}\n"
            f"🆔 ID: {sender.id}\n\n"
            f"Кому: {receiver_id}"
        )
    )


    # Даём отправителю свою ссылку
    if sender_id not in users:
        users[sender_id] = create_code()
        save_users(users)

    new_link = f"https://t.me/{BOT_NAME}?start={users[sender_id]}"


    await update.message.reply_text(
        f"✅ Сообщение отправлено!\n\n"
        f"💌 Твоя ссылка:\n{new_link}"
    )


    del waiting_users[sender_id]


app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(
    MessageHandler(filters.TEXT & ~filters.COMMAND, message_handler)
)


print("Бот запущен!")
app.run_polling()

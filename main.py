
import os
import json
from datetime import time
from zoneinfo import ZoneInfo
from telegram import Update
from telegram.ext import (
    Application, CommandHandler, ContextTypes
)

TOKEN = os.environ["BOT_TOKEN"]
OWNER_ID = int(os.environ["OWNER_ID"])
TZ = ZoneInfo("Asia/Tashkent")
FILE = "tasks.json"

def load_tasks():
    if os.path.exists(FILE):
        with open(FILE, "r") as f:
            return json.load(f)
    return []

def save_tasks(tasks):
    with open(FILE, "w") as f:
        json.dump(tasks, f, ensure_ascii=False)

def allowed(update):
    return update.effective_user.id == OWNER_ID

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        return
    await update.message.reply_text(
        "Assalomu alaykum! Men sizning AI kotibingizman.\n\n"
        "/add vazifa — vazifa qo'shish\n"
        "/list — vazifalar\n"
        "/done raqam — bajarildi"
    )

async def add(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        return
    task = " ".join(context.args)
    if not task:
        await update.message.reply_text("Masalan: /add Mijozga telefon qilish")
        return
    tasks = load_tasks()
    tasks.append({"task": task, "done": False})
    save_tasks(tasks)
    await update.message.reply_text("Vazifa saqlandi: " + task)

async def listing(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        return
    tasks = load_tasks()
    if not tasks:
        await update.message.reply_text("Hozircha vazifalar yo'q.")
        return
    msg = "\n".join(
        f"{i+1}. {'✅' if t['done'] else '⬜'} {t['task']}"
        for i, t in enumerate(tasks)
    )
    await update.message.reply_text(msg)

async def done(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not allowed(update):
        return
    if not context.args or not context.args[0].isdigit():
        await update.message.reply_text("Masalan: /done 1")
        return
    tasks = load_tasks()
    n = int(context.args[0]) - 1
    if 0 <= n < len(tasks):
        tasks[n]["done"] = True
        save_tasks(tasks)
        await update.message.reply_text("Vazifa bajarildi! ✅")
    else:
        await update.message.reply_text("Bunday vazifa topilmadi.")

async def morning(context: ContextTypes.DEFAULT_TYPE):
    await context.bot.send_message(
        OWNER_ID,
        "Xayrli tong! ☀️ Bugungi rejangiz qanday?\n/list orqali vazifalarni ko'ring."
    )

async def evening(context: ContextTypes.DEFAULT_TYPE):
    tasks = load_tasks()
    pending = sum(not t["done"] for t in tasks)
    await context.bot.send_message(
        OWNER_ID,
        f"Kechki hisobot 🌙\nJami vazifalar: {len(tasks)}\n"
        f"Bajarilmagan: {pending}\nErtangi kunni rejalashtiramizmi?"
    )

def main():
    app = Application.builder().token(TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("add", add))
    app.add_handler(CommandHandler("list", listing))
    app.add_handler(CommandHandler("done", done))

    app.job_queue.run_daily(
        morning, time=time(9, 0, tzinfo=TZ)
    )
    app.job_queue.run_daily(
        evening, time=time(21, 0, tzinfo=TZ)
    )
    app.run_polling()

if __name__ == "__main__":
    main()

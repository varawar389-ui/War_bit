import os
import json
import random
import asyncio
from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes

# 🔑 توکن ربات
TOKEN = os.getenv("8941143627:AAEvlADSpMwMTzb1O6d8Vm82tpq4K0dMEM8")

# 📢 کانال اعلام جنگ
CHANNEL = "@vara_war1"

# 📂 فایل ذخیره داده‌ها
DATA_FILE = "data.json"

# ⚔️ واحدهای ارتش
UNITS = {
    "پیاده_نظام": 10,
    "تفنگدار": 20,
    "نیزه_دار": 15,
    "سواره_سبک": 40,
    "سواره_سنگین": 70,
    "توپخانه_سبک": 60,
    "توپخانه_سنگین": 100,
    "گارد_سلطنتی": 120,
    "جاسوس": 25,
    "فرمانده": 150,
    "محاصره": 80
}

# ---------------- ذخیره و بارگذاری ----------------
def load_data():
    if not os.path.exists(DATA_FILE):
        return {}
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        return json.load(f)

def save_data(data):
    with open(DATA_FILE, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False)

data = load_data()

# ---------------- شروع ----------------
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)

    if user_id not in data:
        data[user_id] = {
            "country": "نامشخص",
            "army": {k: random.randint(0, 20) for k in UNITS}
        }
        save_data(data)

    await update.message.reply_text(
        "⚔️ ربات جنگی فعال شد!\n"
        "/country <name>\n"
        "/army\n"
        "/war <enemy_id>"
    )

# ---------------- ثبت کشور ----------------
async def country(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)
    name = " ".join(context.args)

    if not name:
        await update.message.reply_text("❌ اسم کشور را وارد کن")
        return

    data[user_id] = data.get(user_id, {})
    data[user_id]["country"] = name

    if "army" not in data[user_id]:
        data[user_id]["army"] = {k: random.randint(0, 20) for k in UNITS}

    save_data(data)

    await update.message.reply_text(f"🏳 کشور ثبت شد: {name}")

# ---------------- نمایش ارتش ----------------
async def army(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_id = str(update.effective_user.id)

    if user_id not in data:
        await update.message.reply_text("❌ اول /start بزن")
        return

    text = "🪖 ارتش شما:\n"
    for unit, count in data[user_id]["army"].items():
        text += f"{unit}: {count}\n"

    await update.message.reply_text(text)

# ---------------- محاسبه قدرت ----------------
def calc_power(army):
    power = 0
    for unit, count in army.items():
        power += UNITS.get(unit, 10) * count
    return power + random.randint(-50, 50)

# ---------------- شروع جنگ ----------------
async def war(update: Update, context: ContextTypes.DEFAULT_TYPE):
    attacker = str(update.effective_user.id)

    if not context.args:
        await update.message.reply_text("❌ /war enemy_id")
        return

    defender = context.args[0]

    if attacker not in data or defender not in data:
        await update.message.reply_text("❌ بازیکن پیدا نشد")
        return

    await update.message.reply_text("⚔ جنگ شروع شد! نتیجه تا ۳۰ دقیقه دیگر اعلام می‌شود...")

    asyncio.create_task(resolve_war(attacker, defender))

# ---------------- پایان جنگ ----------------
async def resolve_war(attacker, defender):
    await asyncio.sleep(1800)  # ۳۰ دقیقه

    atk_power = calc_power(data[attacker]["army"])
    def_power = calc_power(data[defender]["army"])

    if atk_power > def_power:
        result = f"🏆 جنگ تمام شد!\n{data[attacker]['country']} پیروز شد"
    else:
        result = f"🏆 جنگ تمام شد!\n{data[defender]['country']} پیروز شد"

    try:
        await app.bot.send_message(chat_id=CHANNEL, text=result)
    except:
        print("❌ ارسال به کانال ناموفق بود")

# ---------------- اجرای ربات ----------------
app = Application.builder().token(TOKEN).build()

app.add_handler(CommandHandler("start", start))
app.add_handler(CommandHandler("country", country))
app.add_handler(CommandHandler("army", army))
app.add_handler(CommandHandler("war", war))

print("🔥 WAR BOT RUNNING...")
app.run_polling()

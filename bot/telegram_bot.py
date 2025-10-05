import asyncio

from sqlalchemy import select
from telegram import Update, Bot, ReplyKeyboardMarkup, KeyboardButton
from telegram.ext import ApplicationBuilder, CommandHandler, ContextTypes, MessageHandler, filters
import httpx

from shared.database import async_session
from shared.app.models.auth.sms_verification import SMSVerification
from bot.telegram_helper_functions import save_phone_and_chat_id_to_backend
from shared.utils.env_loader import load_env
from shared.utils.phone_utils import format_phone_number

load_env()

from bot.config import log, BOT_TOKEN, BACKEND_URL

# 🔹 Called by the backend to send code to the user via Telegram
async def send_code_to_user(phone_number: str, code: str):
    bot = Bot(token=BOT_TOKEN)
    max_wait_seconds = 180  # 5 minutes
    check_interval = 10     # check every 5 seconds
    elapsed = 0

    log(f"📨 Starting code sender for {phone_number} with code {code}")

    async with httpx.AsyncClient(timeout=10.0, follow_redirects=True) as client:
        while elapsed < max_wait_seconds:
            try:
                log(f"🔍 Checking chat ID for {phone_number} (elapsed: {elapsed}s)")
                resp = await client.get(f"{BACKEND_URL}/telegram/get-chat-id", params={"phone_number": phone_number})
                log(f"🌐 GET /telegram/get-chat-id status: {resp.status_code}")
                if resp.status_code == 200:
                    data = resp.json()
                    chat_id = data.get("tg_chat_id")
                    log(f"➡️ Response data: {data}")
                    if chat_id:
                        await bot.send_message(chat_id=chat_id, text=f"🔐 Sizning verifikatsiya kodingiz:")
                        await bot.send_message(chat_id=chat_id, text=code)
                        log(f"✅ Code sent to {phone_number} (chat_id: {chat_id})")
                        return

            except Exception as e:
                log(f"⚠️ Error during chat ID check or message send: {e}")

            await asyncio.sleep(check_interval)
            elapsed += check_interval

    log(f"❌ Gave up waiting for Telegram chat_id for {phone_number} after {max_wait_seconds} seconds")


# 🔹 User taps /start + phone number link
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    message_text = update.message.text or ""
    args = message_text.split(" ")

    chat_id = str(update.effective_chat.id)
    log(f"🚀 /start triggered by chat_id: {chat_id}, args: {args}")

    # We expect /start verify or just /start
    if len(args) == 2 and args[1].lower() == "verify":
        # Ask user to share contact
        keyboard = ReplyKeyboardMarkup(
            [[KeyboardButton("📱 Raqamimni ulashish", request_contact=True)]],
            one_time_keyboard=True,
            resize_keyboard=True,
        )
        await update.message.reply_text(
            "Iltimos, verifikatsiyadan o'tish uchun raqamingizni ulashing.",
            reply_markup=keyboard,
        )
    else:
        await update.message.reply_text("ℹ️ Ilovani yuklab oling. Tez kunda...")

async def contact_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    contact = update.message.contact
    if contact is None:
        await update.message.reply_text("⚠️ Raqamingizni ulashishingiz kerak.")
        return

    phone_number = contact.phone_number
    if phone_number[0] != '+':
        phone_number = '+' + phone_number

    chat_id = str(update.effective_chat.id)
    log(f"📲 Received phone: {phone_number} from chat_id: {chat_id}")

    try:
        log(f"🔗 Storing chat_id + phone...")
        success = await save_phone_and_chat_id_to_backend(phone_number, chat_id)
        log(f"✅ Store result: {success}")

        if not success:
            await context.bot.send_message(chat_id=chat_id, text="❌ Raqamingizni ulab bo‘lmadi.")
            return

        await context.bot.send_message(chat_id=chat_id, text="✅ Rahmat! Verifikatsiya kodi tez orada boradi.")

        # 🔹 NOW: Try to get the latest verification code
        async with async_session() as db:  # use your actual sessionmaker
            try:
                await SMSVerification.delete_expired(db)  # Make sure this is async

                formatted = format_phone_number(phone_number, None)
                stmt = (
                    select(SMSVerification)
                    .where(SMSVerification.phone_number == formatted)
                    .order_by(SMSVerification.expires_at.desc())
                    .limit(1)
                )

                result = await db.execute(stmt)
                record = result.scalar_one_or_none()

                if record:
                    await context.bot.send_message(chat_id=chat_id, text=f"🔐 Sizning verifikatsiya kodingiz:")
                    await context.bot.send_message(chat_id=chat_id, text=record.verification_code)
                else:
                    await context.bot.send_message(chat_id=chat_id, text=f"Varification code wasn't asked for this number!")
                    log("❌ No verification code found in DB.")
            except Exception as e:
                log(f"❌ Error while fetching verification code: {e}")

    except Exception as e:
        log(f"❌ Exception: {type(e).__name__}: {e}")
        await context.bot.send_message(chat_id=chat_id, text="⚠️ Xatolik yuz berdi.")


_telegram_application = None

def create_application():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(MessageHandler(filters.CONTACT, contact_handler))
    return app

def get_application():
    global _telegram_application
    if _telegram_application is None:
        _telegram_application = create_application()
    return _telegram_application

def set_application(app):
    global _telegram_application
    _telegram_application = app

# Optional run_polling for local testing
def run_bot():
    app = get_application()
    app.run_polling()


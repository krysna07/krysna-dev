import os
import logging
from telegram import Update
from telegram.ext import ApplicationBuilder, ContextTypes, MessageHandler, filters
import httpx
from dotenv import load_dotenv

load_dotenv()

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logger = logging.getLogger(__name__)

TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    user_name = update.effective_user.first_name
    logger.info(f"Pesan dari {user_name}: {user_message}")

    await update.message.reply_text("🤖 OpenCode sedang memproses pesan Anda...")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.post(
                "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent",
                params={"key": GEMINI_API_KEY},
                json={
                    "contents": [{
                        "parts": [{"text": f"Anda adalah asisten AI coding OpenCode. Pertanyaan pengguna: {user_message}"}]
                    }]
                },
                timeout=30.0
            )
            if response.status_code == 200:
                data = response.json()
                reply_text = data["candidates"][0]["content"]["parts"][0]["text"]
            else:
                reply_text = f"Gagal menghubungi API AI: {response.text}"
    except Exception as e:
        reply_text = f"Terjadi kesalahan sistem: {str(e)}"

    await update.message.reply_text(reply_text)

def main():
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN belum disetel di file .env!")
        return

    application = ApplicationBuilder().token(TELEGRAM_BOT_TOKEN).build()
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))

    logger.info("Bot Telegram OpenCode aktif dan mendengarkan pesan...")
    application.run_polling()

if __name__ == "__main__":
    main()

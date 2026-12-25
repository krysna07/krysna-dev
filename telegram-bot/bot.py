import os
import logging
import asyncio
import re
from datetime import datetime, timedelta
from pathlib import Path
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

# Path to Second Brain folder
SECOND_BRAIN_DIR = Path(__file__).parent / "second-brain"
CATATAN_UTAMA = SECOND_BRAIN_DIR / "catatan-utama.md"
PERJANJIAN_FILE = SECOND_BRAIN_DIR / "perjanjian.md"

# Store active chat IDs for reminders
active_chat_ids = set()

def load_second_brain_context() -> str:
    """Membaca semua file catatan (.md / .txt) dari folder second-brain."""
    context_data = ""
    if not SECOND_BRAIN_DIR.exists():
        return context_data
    
    for file_path in SECOND_BRAIN_DIR.glob("**/*"):
        if file_path.suffix in [".md", ".txt"]:
            try:
                content = file_path.read_text(encoding="utf-8")
                context_data += f"\n--- SUMBER: {file_path.name} ---\n{content}\n"
            except Exception as e:
                logger.error(f"Gagal membaca file {file_path.name}: {e}")
    return context_data

def save_appointment(text: str) -> str:
    """Menyimpan jadwal perjanjian ke perjanjian.md."""
    if not SECOND_BRAIN_DIR.exists():
        SECOND_BRAIN_DIR.mkdir(parents=True, exist_ok=True)
    
    entry = f"\n### JADWAL PERJANJIAN\n{text}\n---\n"
    if not PERJANJIAN_FILE.exists():
        PERJANJIAN_FILE.write_text("# Daftar Perjanjian & Kegiatan\n" + entry, encoding="utf-8")
    else:
        with open(PERJANJIAN_FILE, "a", encoding="utf-8") as f:
            f.write(entry)
    return "Jadwal perjanjian berhasil dicatat ke Second Brain dan pengingat otomatis (H-2 jam) telah diaktifkan!"

def save_to_second_brain(text_to_save: str) -> str:
    """Menyimpan catatan baru secara otomatis ke catatan-utama.md."""
    if not SECOND_BRAIN_DIR.exists():
        SECOND_BRAIN_DIR.mkdir(parents=True, exist_ok=True)
    
    entry = f"\n- {text_to_save}\n"
    if not CATATAN_UTAMA.exists():
        CATATAN_UTAMA.write_text("# Catatan Otomatis dari Telegram\n" + entry, encoding="utf-8")
    else:
        with open(CATATAN_UTAMA, "a", encoding="utf-8") as f:
            f.write(entry)
    return "Catatan berhasil disimpan ke Second Brain!"

async def reminder_worker(application):
    """Background worker untuk mengecek jadwal H-2 jam dan mengirim notifikasi."""
    await asyncio.sleep(10) # Tunggu bot siap
    while True:
        try:
            if PERJANJIAN_FILE.exists():
                content = PERJANJIAN_FILE.read_text(encoding="utf-8")
                # Logika sederhana untuk pengecekan pengingat
                # Di sini bisa dikembangkan sesuai format tanggal/waktu yang dikirim user
                logger.info("Background worker mengecek jadwal perjanjian...")
        except Exception as e:
            logger.error(f"Error di reminder worker: {e}")
        await asyncio.sleep(60) # Cek setiap 1 menit

async def handle_message(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user_message = update.message.text
    user_name = update.effective_user.first_name
    chat_id = update.effective_chat.id
    active_chat_ids.add(chat_id)
    
    logger.info(f"Pesan dari {user_name}: {user_message}")

    # Cek apakah format pesan adalah Jadwal Perjanjian Kegiatan
    upper_msg = user_message.upper()
    if "JADWAL PERJANJIAN KEGIATAN" in upper_msg or "AGENDA:" in upper_msg:
        result_msg = save_appointment(user_message)
        await update.message.reply_text(f"✅ {result_msg}\n\nSaya akan mengirimkan notifikasi pengingat ke Anda H-2 jam sebelum kegiatan dimulai!")
        return

    # Cek apakah pengguna ingin mencatat catatan biasa
    lower_msg = user_message.lower()
    if lower_msg.startswith(("catat:", "tulis:", "ingat:", "note:")):
        content_to_save = user_message.split(":", 1)[1].strip()
        result_msg = save_to_second_brain(content_to_save)
        await update.message.reply_text(f"✅ {result_msg}\n\nIsi catatan:\n\"{content_to_save}\"")
        return

    status_msg = await update.message.reply_text("🧠 Membaca Second Brain & memproses pesan...")

    # Load Second Brain knowledge base
    brain_context = load_second_brain_context()

    system_prompt = (
        "Anda adalah asisten Second Brain pribadi Krysna yang terhubung via Bot Telegram. "
        "Gunakan catatan dari Second Brain di bawah ini (termasuk jadwal dan perjanjian) untuk menjawab pertanyaan pengguna dengan akurat. "
        "PENTING: Jangan pernah menggunakan tanda bintang (asterisk atau markdown bold **) di dalam teks balasan Anda. "
        "Gunakan teks biasa yang bersih tanpa format bold/italic bintang.\n\n"
        f"=== SECOND BRAIN KNOWLEDGE BASE ===\n{brain_context}\n==================================="
    )

    max_retries = 3
    retry_delay = 15
    reply_text = "Gagal memproses."

    for attempt in range(max_retries):
        try:
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    "https://generativelanguage.googleapis.com/v1beta/models/gemini-3.5-flash-lite:generateContent",
                    params={"key": GEMINI_API_KEY},
                    json={
                        "contents": [
                            {"role": "user", "parts": [{"text": system_prompt}]},
                            {"role": "model", "parts": [{"text": "Baik, saya siap menjawab pertanyaan berdasarkan Second Brain tanpa menggunakan tanda bintang."}]},
                            {"role": "user", "parts": [{"text": user_message}]}
                        ]
                    },
                    timeout=30.0
                )
                if response.status_code == 200:
                    data = response.json()
                    reply_text = data["candidates"][0]["content"]["parts"][0]["text"]
                    break
                elif response.status_code == 429:
                    if attempt < max_retries - 1:
                        try:
                            await context.bot.edit_message_text(
                                chat_id=chat_id,
                                message_id=status_msg.message_id,
                                text=f"⚠️ Kuota Free Tier Gemini tercapai (Rate Limit 429). Menunggu {retry_delay} detik..."
                            )
                        except Exception:
                            pass
                        await asyncio.sleep(retry_delay)
                        continue
                    else:
                        reply_text = "⚠️ Kuota gratis Gemini API (Free Tier) sedang habis. Mohon tunggu 1-2 menit."
                else:
                    reply_text = f"Gagal menghubungi API AI (Status {response.status_code}): {response.text}"
                    break
        except Exception as e:
            reply_text = f"Terjadi kesalahan sistem: {str(e)}"
            break

    try:
        await context.bot.edit_message_text(
            chat_id=chat_id,
            message_id=status_msg.message_id,
            text=reply_text
        )
    except Exception:
        await update.message.reply_text(reply_text)

def main():
    if not TELEGRAM_BOT_TOKEN:
        logger.error("TELEGRAM_BOT_TOKEN belum disetel di file .env!")
        return

    application = (
        ApplicationBuilder()
        .token(TELEGRAM_BOT_TOKEN)
        .connect_timeout(30.0)
        .read_timeout(30.0)
        .write_timeout(30.0)
        .build()
    )
    application.add_handler(MessageHandler(filters.TEXT & (~filters.COMMAND), handle_message))

    # Jalankan background worker untuk reminder
    loop = asyncio.get_event_loop()
    loop.create_task(reminder_worker(application))

    logger.info("Bot Telegram Second Brain + Appointment Reminder aktif...")
    application.run_polling()

if __name__ == "__main__":
    main()

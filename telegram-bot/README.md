# OpenCode Telegram Bot Bridge

Bot Telegram yang terhubung langsung dengan asisten AI OpenCode (menggunakan Google Gemini API).

## Cara Setup & Menjalankan:
1. Buat bot baru di Telegram lewat **@BotFather** dan salin **Bot Token** Anda.
2. Buat file `.env` di dalam folder `telegram-bot/` dengan format berikut:
   ```env
   TELEGRAM_BOT_TOKEN=token_bot_telegram_anda
   GEMINI_API_KEY=api_key_gemini_anda
   ```
3. Install dependensi Python:
   ```bash
   pip install -r requirements.txt
   ```
4. Jalankan bot:
   ```bash
   python bot.py
   ```

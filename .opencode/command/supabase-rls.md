# /supabase-rls — Supabase RLS & Migration Security

Periksa atau rancang aturan Row Level Security (RLS) dan migrasi SQL Supabase dengan prinsip keamanan berikut:
1. **Prinsip Hak Istimewa Minimum (Least Privilege):** Pastikan kebijakan RLS (`USING` dan `WITH CHECK`) membatasi akses baca/tulis hanya untuk pengguna yang berhak (`auth.uid() = user_id`).
2. **Keamanan Migrasi:** Hindari DROP tabel atau kolom tanpa konfirmasi. Pastikan migration dapat dijalankan ulang secara aman (*idempotent*).
3. **Validasi Peran (Roles):** Periksa pemisahan akses antara `authenticated`, `anon`, dan `service_role`.

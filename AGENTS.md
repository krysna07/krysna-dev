# AGENTS.md — Panduan Agen & Konvensi Proyek

## 1. Ringkasan Stack & Arsitektur
- **Lingkungan Kerja:** Root direktori `C:\Users\KRYSNA`.
- **Teknologi Utama:** Mendukung Web (Node.js/React/Vite/Next.js), Python, serta integrasi Flutter & Supabase sesuai kebutuhan modul.
- **Struktur Proyek:** Modular, memisahkan logika inti, antarmuka pengguna (UI), dan manajemen state.

## 2. Perintah Penting
- **Run / Dev Server:** `npm run dev` / `uv run ...`
- **Build:** `npm run build`
- **Lint / Format:** `npm run lint` / `npx tsc --noEmit`
- **Testing:** `npm test` atau `pytest`

## 3. Aturan Penulisan Kode & Konvensi
- Gunakan TypeScript/JavaScript modern dengan pengetikan yang jelas.
- Penamaan file komponen menggunakan *PascalCase* atau *kebab-case* sesuai konvensi yang ada di sekitar file tersebut.
- Terapkan prinsip Clean Code (DRY, SOLID, KISS).
- Pastikan penanganan error dilakukan secara proaktif.

## 4. Batasan Tegas (Guardrails)
- **Jangan pernah** mengubah file `.env`, file kredensial, atau rahasia sensitif.
- **Jangan pernah** menghapus migration atau schema database (seperti Supabase) tanpa konfirmasi eksplisit dari pengguna.
- **Selalu** jelaskan rencana/langkah perbaikan terlebih dahulu sebelum mengubah lebih dari 2 file.

## 5. Bahasa & Komunikasi
- Gunakan bahasa Indonesia yang ringkas, teknis, dan langsung pada intinya.

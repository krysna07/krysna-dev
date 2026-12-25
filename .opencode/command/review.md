# /review — Code Review & Diff Analysis

Tinjau perubahan `git diff` terbaru (atau file yang dipilih) dengan fokus pada:
1. **Bug Logika & Edge Cases:** Identifikasi alur yang berpotensi gagal, nilai null/undefined yang tidak ditangani, atau *infinite loop*.
2. **Keamanan:** Periksa potensi celah injeksi, kebocoran data sensitif, atau validasi input yang kurang ketat.
3. **Performa & Clean Code:** Perhatikan penggunaan memori, query yang tidak efisien, duplikasi kode, atau pelanggaran prinsip SOLID/DRY.

Berikan hasil review dalam format ringkas berbahasa Indonesia, disertai saran perbaikan konkret.

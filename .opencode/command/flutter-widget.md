# /flutter-widget — Flutter Widget Refactoring & Design

Bantu merancang atau merefaktor widget Flutter agar bersih dan modular:
1. **Pemisahan Tanggung Jawab:** Pecah widget besar menjadi *StatelessWidget* atau *StatefulWidget* kecil yang reusable.
2. **Manajemen State:** Sesuaikan dengan pendekatan state management proyek (Provider, Bloc, Riverpod, atau setState lokal).
3. **Konvensi & Performa:** Terapkan `const` constructor di mana pun memungkinkan, hindari *rebuild* yang tidak perlu, dan patuhi panduan Material Design / Cupertino.

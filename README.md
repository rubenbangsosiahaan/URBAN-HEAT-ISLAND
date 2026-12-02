# Analisis Peta Panas FMIPA UGM (Math, Statistika, Aktuaria)

## Daftar File Utama
- `peta_panas_fmipa.html` : Data sumber mentah
- `01_matematika_spasial_uhi.py` : Ekstraksi data, model spasial IDW, & profil UHI
- `02_statistika_korelasi_regresi.py` : Matriks korelasi, regresi linear, & One-Way ANOVA
- `03_aktuaria_risiko_paparan_panas.py` : Matriks level bahaya, skor exposure, & prioritas mitigasi

## Cara Menjalankan Ulang (Opsional)
1. Install library: `pip install -r requirements.txt`
2. Jalankan berurutan mulai dari `01` -> `02` -> `03` (skrip `02` dan `03` membaca CSV hasil dari `01`).
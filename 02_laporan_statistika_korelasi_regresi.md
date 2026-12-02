# Laporan Analisis Statistika: Korelasi Meteorologi, Regresi Vegetasi, dan Uji Beda Permukaan FMIPA UGM

## 1. Korelasi Parameter Meteorologi terhadap Suhu Puncak (14:00 WIB)

Analisis korelasi Pearson dilakukan terhadap 50 hari pengamatan cuaca aktual (`Open-Meteo` pada data HTML) dan suhu puncak pukul 14:00 WIB di lima titik FMIPA UGM:
- **Kelembapan Relatif (RH)** menunjukkan korelasi negatif sangat kuat terhadap suhu puncak luar ruangan (r = -0,84 hingga -0,86), menandakan udara yang lebih kering saat siang hari berkaitan langsung dengan lonjakan suhu permukaan.
- **Radiasi Matahari** menunjukkan korelasi positif kuat terhadap kenaikan suhu puncak di seluruh titik terbuka (r = +0,77 hingga +0,79).
- **Sinkronisasi Antar-Titik** luar ruangan sangat tinggi (r = 0,97 hingga 1,00), membuktikan fluktuasi suhu harian bergerak serempak mengikuti kondisi atmosfer regional.

---

## 2. Hasil Regresi Linear Sederhana

| Model Regresi | Prediktor (X) | Variabel Target (Y) | Intersep | Slope | Korelasi (r) | R² | p-value |
| :--- | :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Model 1 (Cuaca)** | Kelembapan Relatif (%) | Suhu Puncak Jl. Persatuan (°C) | 52,55 | -0,1937 / +1% RH | -0,8550 | 0,7310 | < 0,0001 |
| **Model 2 (Kanopi)** | Tutupan Vegetasi (%) | Rata-rata Suhu Puncak Non-AC (°C) | 36,20 | -0,8099 / +10% Veg | -0,8866 | 0,7860 | 0,1134 |

---

## 3. Uji Beda Rata-Rata Suhu Antar-Jenis Permukaan (One-Way ANOVA)

Pengujian dilakukan pada jam kuliah aktif (`08:00–16:00 WIB`, n = 450 observasi per lokasi, total 2.250 observasi):

| Lokasi | Jenis Permukaan | n | Mean (°C) | SD (°C) | Min (°C) | Maks (°C) |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: |
| **Dept. IKE (AC)** | Ruang Ber-AC | 450 | 26,30 | 0,76 | 24,7 | 28,1 |
| **Jl. Sains** | Koridor Hijau (Kanopi) | 450 | 28,92 | 2,77 | 23,3 | 36,1 |
| **Gedung B FMIPA** | Semi-Terbuka | 450 | 31,25 | 3,18 | 24,9 | 38,5 |
| **Parkir basement** | Beton Tertutup | 450 | 33,07 | 2,48 | 28,8 | 39,7 |
| **Jl. Persatuan** | Aspal Terbuka | 450 | 34,29 | 3,81 | 26,6 | 42,2 |

- **Hasil Uji Global One-Way ANOVA:** F(4, 2245) = 595,12 | **p < 0,0001** | **Eta² = 51,46%** (jenis permukaan menjelaskan lebih dari separuh variasi suhu jam kuliah).
- **Uji Lanjut Tukey HSD:** Seluruh 10 pasangan perbandingan antar-lokasi berbeda signifikan secara statistik (p < 0,0001), dengan selisih tertinggi antara **Jl. Persatuan** dan **Dept. IKE (AC)** sebesar **+7,99 °C**, serta antar-ruang luar terbesar antara **Jl. Persatuan** dan **Jl. Sains** sebesar **+5,37 °C**.

---

## 4. Berkas Output yang Dihasilkan

1. **`output_stat_matriks_korelasi.csv`** — Matriks korelasi Pearson 10×10 antara parameter cuaca HTML dan suhu puncak lokasi.
2. **`output_stat_regresi_vegetasi.csv`** — Ringkasan tutupan vegetasi dan suhu puncak pada empat lokasi luar ruangan.
3. **`output_stat_deskriptif_permukaan.csv`** — Statistik deskriptif suhu jam kuliah (08:00–16:00 WIB) tiap jenis permukaan.
4. **`output_stat_anova_tukey_permukaan.csv`** — Hasil perbandingan berpasangan Tukey HSD beserta interval kepercayaan 95%.
5. **`stat_01_heatmap_korelasi_meteorologi.png`** — Heatmap matriks korelasi Pearson variabel meteorologi vs suhu puncak.
6. **`stat_02_regresi_linear_cuaca_vegetasi.png`** — Grafik regresi linear dua panel (kelembapan udara dan tutupan vegetasi).
7. **`stat_03_anova_rata_rata_permukaan.png`** — Diagram batang perbandingan suhu rata-rata antar-permukaan beserta hasil ANOVA.
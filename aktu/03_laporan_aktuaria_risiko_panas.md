# Laporan Analisis Aktuaria: Klasifikasi Level Bahaya, Skor Exposure, dan Prioritas Mitigasi Suhu FMIPA UGM

## 1. Matriks Level Bahaya Suhu (Jam Kuliah 08:00–16:00 WIB)

Klasifikasi level bahaya suhu dibagi menjadi empat tingkat risiko paparan termal:
- **Level 1 — Aman** (< 29 °C)
- **Level 2 — Waspada** (29 – < 33 °C)
- **Level 3 — Bahaya** (33 – < 37 °C)
- **Level 4 — Sangat Bahaya** (≥ 37 °C)

| Lokasi | Mean (°C) | Maks (°C) | Skor Bahaya Rata-Rata | Aman | Waspada | Bahaya | Sangat Bahaya |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Jl. Persatuan** | 34,29 | 42,2 | 2,79 | 12,2% | 21,6% | 40,9% | 25,3% |
| **Parkir basement** | 33,07 | 39,7 | 2,57 | 0,2% | 50,2% | 42,2% | 7,3% |
| **Gedung B FMIPA** | 31,25 | 38,5 | 2,06 | 26,7% | 43,8% | 26,0% | 3,6% |
| **Jl. Sains** | 28,92 | 36,1 | 1,60 | 48,9% | 42,0% | 9,1% | 0,0% |
| **Dept. IKE (AC)** | 26,30 | 28,1 | 1,00 | 100,0% | 0,0% | 0,0% | 0,0% |

---

## 2. Perhitungan Skor Exposure (Durasi & Aktivitas)

Skor *exposure* dihitung melalui perkalian skor bahaya rata-rata (presisi penuh sebelum pembulatan tampilan tabel), durasi paparan standar (`2,0 jam`), dan bobot intensitas aktivitas di lokasi:

$$\text{Skor Exposure} = \text{Skor Bahaya} \times \text{Durasi} \times \text{Bobot Aktivitas}$$

| Peringkat | Lokasi | Aktivitas Tipikal | Skor Bahaya | Durasi | Bobot Aktivitas | Skor Exposure |
| :---: | :--- | :--- | :---: | :---: | :---: | :---: |
| **#1** | **Jl. Persatuan** | Paparan Matahari Langsung | 2,79 | 2,0 jam | 1,35 | **7,54** |
| **#2** | **Parkir basement** | Parkir / Manuver Kendaraan | 2,57 | 2,0 jam | 1,25 | **6,42** |
| **#3** | **Gedung B FMIPA** | Transisi / Tunggu Antar-Kelas | 2,06 | 2,0 jam | 1,00 | **4,13** |
| **#4** | **Jl. Sains** | Jalan Kaki / Mobilitas Kampus | 1,60 | 2,0 jam | 1,15 | **3,69** |
| **#5** | **Dept. IKE (AC)** | Kuliah / Riset Dalam Ruang | 1,00 | 2,0 jam | 0,85 | **1,70** |

---

## 3. Prioritas Rekomendasi Mitigasi

| Rank | Lokasi | Skor Exposure | Level Prioritas | Target Penurunan | Rekomendasi Mitigasi |
| :---: | :--- | :---: | :--- | :---: | :--- |
| **1** | **Jl. Persatuan** | 7,54 | **P1 - Sangat Tinggi** | 2,0 – 3,0 °C | Penambahan kanopi pohon peneduh jalur pejalan kaki & perkerasan ber-albedo tinggi / zona teduh tunggu. |
| **2** | **Parkir basement** | 6,42 | **P2 - Tinggi** | 2,0 – 2,5 °C | Optimalisasi ventilasi mekanis / *exhaust ducting*, pembatasan *idling* kendaraan, dan zona istirahat berventilasi. |
| **3** | **Gedung B FMIPA** | 4,13 | **P3 - Sedang** | 1,5 – 2,0 °C | Penambahan *shading* selasar semi-terbuka, kipas sirkulasi udara, dan penyediaan titik hidrasi di area tunggu. |
| **4** | **Jl. Sains** | 3,69 | **P4 - Rendah-Sedang** | 0,5 – 1,0 °C | Pemeliharaan kerapatan kanopi eksisting dan pengalihan rute jalan kaki puncak siang (12.00–15.00 WIB) ke koridor berkanopi. |
| **5** | **Dept. IKE (AC)** | 1,70 | **P5 - Terkendali** | 0,0 – 0,5 °C | Pemeliharaan rutin filter/setpoint AC (25–26 °C) dan kalibrasi suhu transisi saat mahasiswa masuk dari luar ruangan. |

---

## 4. Visualisasi dan Interpretasi Grafik

### 4.1. Proporsi Level Bahaya Suhu pada Jam Kuliah Aktif
![Matriks Level Bahaya Suhu](aktuaria_01_matriks_level_bahaya.png)
- **Interpretasi:** Grafik batang bertumpuk memperlihatkan distribusi waktu paparan termal selama jam operasional kampus (08:00–16:00 WIB). **Jl. Persatuan** memiliki proporsi risiko tertinggi karena **66,2%** waktunya berada pada kategori **Bahaya** (40,9%) dan **Sangat Bahaya ≥ 37 °C** (25,3%). **Parkir basement** hampir tidak memiliki jam **Aman** (hanya 0,2%) dengan 92,4% waktu didominasi status **Waspada** dan **Bahaya**, sedangkan **Jl. Sains** mampu mempertahankan hampir separuh jam kuliah (48,9%) tetap pada zona **Aman** tanpa sekalipun menyentuh kategori **Sangat Bahaya**.

### 4.2. Peringkat Skor Exposure dan Prioritas Mitigasi
![Peringkat Skor Exposure](aktuaria_02_skor_exposure_prioritas.png)
- **Interpretasi:** Grafik peringkat menggabungkan tingkat bahaya suhu dengan durasi standar (2,0 jam) dan bobot intensitas aktivitas di tiap lokasi. **Jl. Persatuan** menempati peringkat pertama (**Skor Exposure 7,54 — Prioritas P1**) disusul **Parkir basement** (**6,42 — Prioritas P2**), sehingga keduanya menjadi target utama intervensi fisik kampus (penambahan vegetasi peneduh jalur pejalan kaki dan optimalisasi ventilasi mekanis basement).

---
## 5. Berkas Output yang Dihasilkan

1. **`output_aktuaria_matriks_bahaya.csv`** — Proporsi waktu paparan per kategori bahaya dan skor bahaya rata-rata tiap lokasi.
2. **`output_aktuaria_skor_exposure.csv`** — Rincian perhitungan skor *exposure* dan peringkat risiko antar-titik.
3. **`output_aktuaria_prioritas_mitigasi.csv`** — Matriks prioritas intervensi (`P1`–`P5`), target penurunan suhu, dan tindakan mitigasi teknis.
4. **`aktuaria_01_matriks_level_bahaya.png`** — Diagram batang bertumpuk proporsi level bahaya suhu pada jam kuliah aktif.
5. **`aktuaria_02_skor_exposure_prioritas.png`** — Grafik peringkat skor *exposure* paparan panas per lokasi FMIPA UGM.
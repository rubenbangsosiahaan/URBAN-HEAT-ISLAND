# Laporan Pemodelan Matematis Distribusi Spasial-Temporal & Intensitas *Urban Heat Island* (UHI) Mikro FMIPA UGM

## 1. Sumber Data dan Rekonstruksi Domain Pengamatan

Pemodelan matematis ini dibangun menggunakan data meteorologi harian aktual Open-Meteo selama **50 hari** (5 Oktober – 23 November 2026) yang diekstrak dari konstanta `D` dan koordinat stasiun `S` pada aplikasi `peta_panas_fmipa.html`. Data harian tersebut direkonstruksi menjadi deret waktu resolusi per jam ($50 \text{ hari} \times 24 \text{ jam} = 1.200$ titik waktu) pada lima titik pengamatan di kawasan FMIPA UGM dengan kerangka koordinat skematik kanvas $700 \times 520$:

| Kode Stasiun | Nama Lokasi | Karakteristik Lingkungan Termal | Koordinat Spasial $(x_i, y_i)$ |
| :--- | :--- | :--- | :---: |
| `ike` | **Dept. IKE (AC)** | Ruang dalam berpendingin udara (kontrol *indoor*) | $(262, 322)$ |
| `sains` | **Jl. Sains** | Jalur hijau dengan tutupan kanopi vegetasi rapat | $(300, 441)$ |
| `b` | **Gedung B FMIPA** | Area selasar/pelataran kampus semi-terbuka | $(450, 195)$ |
| `bs` | **Parkir Basement** | Area parkir tertutup dengan kapasitas simpan panas tinggi | $(470, 372)$ |
| `per` | **Jl. Persatuan** | Koridor jalan raya beraspal terbuka tanpa naungan | $(597, 262)$ |

Selain variabel suhu basis harian ($T_{\min}, \bar{T}, T_{\max}$), dataset HTML juga menyertakan lima parameter meteorologi harian pendukung: kelembapan relatif (57%–89%, rata-rata 77,58%), kecepatan angin (2,8–8,0 km/jam, rata-rata 5,84 km/jam), radiasi matahari (5,7–22,0 MJ/m², rata-rata 13,41 MJ/m²), suhu terasa rata-rata (29,9–33,7 °C), dan suhu terasa maksimum (32,7–40,6 °C).

---

## 2. Formulasi Model Matematis

### 2.1. Model Gelombang Diurnal Sepotong (*Piecewise Cosine Model*)
Siklus pemanasan radiatif matahari harian pada jam ke-$h \in \{0, 1, \dots, 23\}$ (WIB) dimodelkan menggunakan fungsi gelombang kosinus sepotong $f(h) \in [0, 1]$ yang mencapai titik minimum pada pukul `05:30 WIB` ($f = 0$) dan puncak radiasi termal pada pukul `14:00 WIB` ($f = 1$):

$$f(h) = \begin{cases} \dfrac{1}{2}\left[1 - \cos\left(\dfrac{\pi(h - 5.5)}{8.5}\right)\right], & 5.5 \le h \le 14.0 \\ \dfrac{1}{2}\left[1 + \cos\left(\dfrac{\pi((h - 14.0) \bmod 24)}{15.5}\right)\right], & \text{lainnya} \end{cases}$$

Berdasarkan fungsi gelombang diurnal tersebut, suhu udara basis lingkungan FMIPA UGM pada hari ke-$d$ dan jam ke-$h$ dirumuskan sebagai interpolasi linear antara suhu minimum harian $T_{\min,d}$ dan suhu maksimum harian $T_{\max,d}$:

$$T_{\text{basis}}(d, h) = T_{\min,d} + \left(T_{\max,d} - T_{\min,d}\right) f(h)$$

### 2.2. Sistem Persamaan Termal Mikro per Lokasi
Setiap lokasi $i \in \{\text{ike}, \text{sains}, \text{b}, \text{bs}, \text{per}\}$ memiliki respons termodinamika spesifik terhadap suhu udara basis $T_{\text{basis}}(d, h)$ yang dimodelkan melalui sistem persamaan berikut:

1. **Jl. Persatuan (Amplifikasi Panas Aspal Terbuka):**
   $$T_{\text{per}}(d, h) = T_{\text{basis}}(d, h) + 1.5 + 3.5 f(h) + \varepsilon_{d,h,\text{per}}$$
   Permukaan perkerasan aspal menyerap radiasi matahari secara intensif sehingga menghasilkan tambahan beban panas hingga +5,0 °C di atas suhu udara ambien pada puncak siang hari.

2. **Parkir Basement (Inersia Termal dan *Time-Lag* 2 Jam):**
   $$T_{\text{bs}}(d, h) = 0.7 T_{\text{basis}}(d, h - 2) + 0.3 \bar{T}_d + 5.0 + \varepsilon_{d,h,\text{bs}}$$
   Struktur beton tertutup dan sirkulasi udara terbatas menyebabkan pergeseran fasa (*time-lag*) pemanasan selama 2 jam serta efek perangkap panas (*heat trapping*) sebesar +5,0 °C yang bertahan hingga malam hari.

3. **Gedung B FMIPA (Pelataran Semi-Terbuka):**
   $$T_{\text{b}}(d, h) = T_{\text{basis}}(d, h) + 0.3 + 1.0 f(h) + \varepsilon_{d,h,\text{b}}$$

4. **Jl. Sains (Efek Pendinginan Evapotranspirasi Vegetasi):**
   $$T_{\text{sains}}(d, h) = T_{\text{basis}}(d, h) - 0.8 - 0.7 f(h) + \varepsilon_{d,h,\text{sains}}$$
   Naungan tajuk pohon dan evapotranspirasi vegetasi meredam suhu udara hingga −1,5 °C lebih sejuk dibandingkan suhu udara basis pada siang hari.

5. **Dept. IKE (Kontrol Ruang Dalam Ber-AC):**
   $$T_{\text{ike}}(d, h) = 25.0 + 0.25\left(T_{\text{basis}}(d, h) - 25.0\right) + \varepsilon_{d,h,\text{ike}}$$
   Sistem pendingin ruangan meredam 75% fluktuasi suhu luar sehingga suhu ruangan stabil di sekitar 25,0–26,9 °C.

*Catatan:* Suku $\varepsilon_{d,h,k} = 0.25\sin(12.9 d + 7.3 h + 3.1 k)$ merepresentasikan fluktuasi mikro-turbulensi deterministik antar-jam dan antar-titik ($k \in \{0,1,2,3,4\}$).

### 2.3. Formulasi Intensitas *Urban Heat Island* (UHI) Mikro
Intensitas UHI mikro pada setiap jam ke-$h$ didefinisikan sebagai gradien selisih suhu spasial antara titik terpanas dan titik terdingin pada waktu yang bersamaan:

$$\text{UHI}_{\text{total}}(d, h) = \max_{i \in S} T_i(d, h) - \min_{i \in S} T_i(d, h)$$

$$\text{UHI}_{\text{outdoor}}(d, h) = \max_{i \in S_{\text{out}}} T_i(d, h) - \min_{i \in S_{\text{out}}} T_i(d, h)$$

dengan $S_{\text{out}} = \{\text{sains}, \text{b}, \text{bs}, \text{per}\}$ merepresentasikan seluruh titik luar ruangan/semi-terbuka tanpa intervensi AC mekanis.

### 2.4. Model Interpolasi Spasial Kontinu 2D (*Inverse Distance Weighting* / IDW)
Untuk memetakan distribusi medan suhu kontinu $T(x, y, h)$ pada sembarang koordinat $(x, y) \in [0, 700] \times [0, 520]$ di kawasan FMIPA UGM, digunakan metode interpolasi *Inverse Distance Weighting* (IDW) berpangkat $p = 2$:

$$T(x, y, h) = \frac{\sum_{i=1}^{5} w_i(x, y) \overline{T}_i(h)}{\sum_{i=1}^{5} w_i(x, y)}, \quad w_i(x, y) = \frac{1}{(x - x_i)^2 + (y - y_i)^2 + \delta}$$

dengan $\overline{T}_i(h)$ adalah suhu rata-rata 50 hari pada stasiun ke-$i$ dan jam ke-$h$, serta $\delta = 10^{-6}$ sebagai parameter regularisasi untuk mencegah singularitas tepat di titik stasiun.

---

## 3. Hasil Komputasi dan Analisis Kuantitatif

### 3.1. Profil Termal dan Laju Pemanasan per Titik Pengamatan
Hasil evaluasi numerik pada 1.200 titik waktu pengamatan disajikan pada tabel berikut:

| Titik Pengamatan | Rata-rata Harian (°C) | Std. Dev (°C) | Min–Maks Absolut (°C) | Rentang Diurnal (°C) | Pagi 08.00 (°C) | Siang 12.00 (°C) | Puncak 14.00 (°C) | Sore 16.00 (°C) | Malam 21.00 (°C) | Lonjakan 08→14 (°C) | Laju Panas Maks (°C/jam) |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: | :---: |
| **Basis Udara (Open-Meteo)** | 28,19 | 3,33 | 22,1 – 37,4 | 15,3 | 25,58 | 31,39 | 32,53 | 32,18 | 28,85 | +6,95 | 1,58 |
| **Dept. IKE (AC)** | 25,80 | 0,85 | 24,1 – 28,1 | 4,0 | 25,13 | 26,63 | 26,87 | 26,77 | 25,93 | +1,74 | 0,41 |
| **Jl. Sains** | 27,04 | 3,10 | 21,2 – 36,1 | 14,9 | 24,65 | 29,96 | 31,04 | 30,73 | 27,67 | +6,38 | 1,44 |
| **Gedung B FMIPA** | 28,99 | 3,66 | 22,4 – 38,5 | 16,1 | 26,06 | 32,59 | 33,82 | 33,41 | 29,69 | +7,76 | 1,79 |
| **Parkir basement** | 32,89 | 2,42 | 28,8 – 39,7 | 10,9 | 29,92 | 33,14 | 35,14 | 35,95 | 34,52 | +5,22 | 1,09 |
| **Jl. Persatuan** | 31,44 | 4,50 | 23,6 – 42,2 | 18,6 | 27,76 | 35,96 | 37,52 | 37,01 | 32,34 | +9,76 | 2,24 |

**Temuan Kunci:**
1. **Karakteristik Pemanasan Cepat vs. Retensi Panas:** **Jl. Persatuan** mencatat suhu puncak ekstrem tertinggi (**42,2 °C** absolut; rata-rata **37,52 °C** pada 14.00 WIB) dengan laju pemanasan tercepat mencapai **2,24 °C/jam** dan lonjakan pagi-ke-siang sebesar **+9,76 °C**. Sebaliknya, **Parkir basement** memiliki rata-rata harian tertinggi (**32,89 °C**) dengan simpangan baku lebih kecil (**2,42 °C**) karena panas terakumulasi sepanjang hari dan baru mencapai puncaknya pada pukul **16.00 WIB (35,95 °C)**.
2. **Efektivitas Pendinginan Vegetasi:** **Jl. Sains** secara konsisten menjadi titik luar ruangan terdingin sepanjang 24 jam, mampu meredam suhu puncak siang sebesar **6,48 °C** lebih rendah dibandingkan Jl. Persatuan (**31,04 °C** vs **37,52 °C**).

### 3.2. Dinamika Intensitas *Urban Heat Island* (UHI) pada Jam Kunci
Evaluasi intensitas UHI lintas waktu menunjukkan fenomena pergeseran pusat panas (*hotspot shifting*) antara siang dan malam hari:

| Waktu (WIB) | Rata-rata Outdoor FMIPA (°C) | $\text{UHI}_{\text{total}}$ Rata-rata (°C) | $\text{UHI}_{\text{outdoor}}$ Rata-rata (°C) | $\text{UHI}_{\text{outdoor}}$ Maksimum (°C) | Titik Terpanas Dominan | Titik Terdingin Outdoor |
| :--- | :---: | :---: | :---: | :---: | :--- | :--- |
| **05:00** | 25,72 | 7,17 | 7,17 | 8,10 | Parkir basement | Jl. Sains |
| **08:00** | 27,10 | 5,32 | 5,27 | 5,60 | Parkir basement | Jl. Sains |
| **12:00** | 32,91 | 9,33 | 6,00 | 6,50 | Jl. Persatuan | Jl. Sains |
| **14:00** | 34,38 | 10,65 | 6,48 | 6,90 | Jl. Persatuan | Jl. Sains |
| **16:00** | 34,28 | 10,24 | 6,29 | 6,90 | Jl. Persatuan | Jl. Sains |
| **21:00** | 31,06 | 8,60 | 6,85 | 7,40 | Parkir basement | Jl. Sains |

- **Periode Siang–Sore (11.00–18.00 WIB):** Intensitas UHI mikro mencapai puncaknya pada pukul **14:00 WIB** dengan $\text{UHI}_{\text{total}} = 10,65$ °C (kontras antara **Jl. Persatuan** sebesar 37,52 °C dan ruang ber-AC **Dept. IKE** sebesar 26,87 °C) serta $\text{UHI}_{\text{outdoor}} = 6,48$ °C (kontras antara **Jl. Persatuan** dan koridor hijau **Jl. Sains** sebesar 31,04 °C).
- **Periode Malam–Pagi (19.00–10.00 WIB):** Terjadi pergeseran pusat panas (*hotspot shifting*) menuju **Parkir basement**. Akibat kapasitas simpan panas struktur beton dan lambatnya pelepasan kalor malam hari (*thermal lag* 2 jam), Parkir basement tetap bertahan di suhu 34,52 °C pada pukul 21:00 WIB dan mempertahankan gradien $\text{UHI}_{\text{outdoor}}$ sebesar **6,85–7,17 °C** hingga menjelang subuh (05:00 WIB).

---
## 4. Visualisasi dan Interpretasi Grafik

### 4.1. Perbandingan Suhu Pagi, Siang, Sore, dan Malam Antar-Lokasi
![Perbandingan Suhu Antar-Titik](math_01_perbandingan_suhu_titik.png)
- **Interpretasi:** Diagram batang memperlihatkan kontras respons termal di empat fase waktu utama. **Jl. Persatuan** mengalami lonjakan paling tajam dari pagi ke puncak siang (27,8 °C ke 37,5 °C), sementara **Parkir basement** menunjukkan inersia termal yang tinggi—suhunya terus naik hingga sore hari (36,0 °C pada 16:00 WIB) dan tetap paling panas pada malam hari (34,5 °C pada 21:00 WIB). Sebaliknya, **Jl. Sains** konsisten menjadi titik luar ruangan paling sejuk di setiap waktu pengamatan.

### 4.2. Dinamika Siklus Diurnal 24 Jam dan Intensitas UHI
![Kurva Diurnal dan UHI](math_02_kurva_diurnal_dan_uhi.png)
- **Interpretasi:** Panel atas menunjukkan pergeseran fasa (*time-lag* 2 jam) pada kurva **Parkir basement** (garis ungu) yang melandai lebih lambat setelah pukul 14:00 WIB dibandingkan kurva aspal terbuka (**Jl. Persatuan**, garis merah). Panel bawah menegaskan bahwa meskipun $\text{UHI}_{\text{total}}$ memuncak pada pukul 14:00 WIB (10,65 °C) akibat kontras dengan ruang ber-AC, intensitas $\text{UHI}_{\text{outdoor}}$ justru meningkat pada malam hingga dini hari (6,85–7,17 °C) karena beton basement menahan panas saat area bervegetasi sudah mendingin.

### 4.3. Model Medan Suhu Spasial 2D (Interpolasi IDW)
![Model Spasial IDW 2D](math_03_model_spasial_idw_2d.png)
- **Interpretasi:** Peta kontur 2D memvisualisasikan pergeseran pusat panas (*hotspot shifting*) di kawasan FMIPA UGM. Pada pukul **14:00 WIB**, gradien panas terpusat di sisi timur (**Jl. Persatuan**, zona merah tua 37,5 °C) dan melandai tajam ke arah barat daya menuju koridor hijau **Jl. Sains** (31,0 °C) serta ruang ber-AC **Dept. IKE** (26,9 °C). Pada pukul **16:00** dan **21:00 WIB**, kantong panas bergeser dan terkonsentrasi di sekitar **Parkir basement** bagian selatan-tengah.

## 5. Berkas Output yang Dihasilkan

1. **`output_math_dataset_lengkap.csv`** — Dataset deret waktu lengkap per jam (50 hari × 24 jam = 1.200 baris) sebagai basis input analisis Statistika dan Aktuaria.
2. **`output_math_ringkasan_titik.csv`** — Ringkasan statistik diurnal, lonjakan suhu pagi-ke-siang, dan laju pemanasan maksimum (°C/jam) tiap lokasi.
3. **`output_math_profil_uhi_per_jam.csv`** — Profil intensitas $\text{UHI}_{\text{total}}$ dan $\text{UHI}_{\text{outdoor}}$ rata-rata maupun maksimum pada setiap jam (00:00–23:00 WIB).
4. **`output_math_grid_spasial_14wib_untuk_CS.csv`** — Medan suhu hasil interpolasi spasial 2D (*IDW*) pada puncak siang 14:00 WIB (140 × 104 titik *grid*).
5. **`math_01_perbandingan_suhu_titik.png`** — Grafik batang perbandingan suhu pagi, puncak siang, sore, dan malam antar-lokasi.
6. **`math_02_kurva_diurnal_dan_uhi.png`** — Kurva siklus diurnal 24 jam dan dinamika intensitas UHI total vs *outdoor*.
7. **`math_03_model_spasial_idw_2d.png`** — Peta kontur distribusi medan suhu 2D FMIPA UGM pada empat fase waktu kunci (08:00, 14:00, 16:00, dan 21:00 WIB).
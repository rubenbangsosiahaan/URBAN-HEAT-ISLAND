import matplotlib
matplotlib.use("Agg")

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt


# ==============================================================================
# 1. PEMUATAN DATA & KLASIFIKASI MATRIKS LEVEL BAHAYA SUHU
# ==============================================================================

STATIONS = [
    {"Kolom": "Dept_IKE_AC_C", "Lokasi": "Dept. IKE (AC)", "Permukaan": "Ruang Ber-AC", "Bobot_Akt": 0.85, "Aktivitas": "Kuliah / Riset Dalam Ruang"},
    {"Kolom": "Jl_Sains_C", "Lokasi": "Jl. Sains", "Permukaan": "Koridor Hijau (Kanopi)", "Bobot_Akt": 1.15, "Aktivitas": "Jalan Kaki / Mobilitas Kampus"},
    {"Kolom": "Gedung_B_FMIPA_C", "Lokasi": "Gedung B FMIPA", "Permukaan": "Semi-Terbuka", "Bobot_Akt": 1.00, "Aktivitas": "Transisi / Tunggu Antar-Kelas"},
    {"Kolom": "Parkir_Basement_C", "Lokasi": "Parkir basement", "Permukaan": "Beton Tertutup", "Bobot_Akt": 1.25, "Aktivitas": "Parkir / Manuver Kendaraan"},
    {"Kolom": "Jl_Persatuan_C", "Lokasi": "Jl. Persatuan", "Permukaan": "Aspal Terbuka", "Bobot_Akt": 1.35, "Aktivitas": "Paparan Matahari Langsung"},
]


def classify_hazard(temp_c: float) -> tuple[int, str]:
    """Klasifikasi level bahaya suhu: 1=Aman (<29°C), 2=Waspada (29-<33°C), 3=Bahaya (33-<37°C), 4=Sangat Bahaya (>=37°C)."""
    if temp_c < 29.0:
        return 1, "Aman"
    elif temp_c < 33.0:
        return 2, "Waspada"
    elif temp_c < 37.0:
        return 3, "Bahaya"
    else:
        return 4, "Sangat Bahaya"


def build_hazard_matrix(df_campus: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for st in STATIONS:
        temps = df_campus[st["Kolom"]].to_numpy()
        scores = [classify_hazard(t)[0] for t in temps]
        labels = [classify_hazard(t)[1] for t in temps]
        n_obs = len(temps)
        rows.append({
            "Lokasi": st["Lokasi"],
            "Jenis_Permukaan": st["Permukaan"],
            "Mean_Suhu_Kuliah_C": round(np.mean(temps), 2),
            "Max_Suhu_Kuliah_C": round(np.max(temps), 2),
            "Skor_Bahaya_Rata2": round(np.mean(scores), 2),
            "Pct_Aman": round(100.0 * labels.count("Aman") / n_obs, 1),
            "Pct_Waspada": round(100.0 * labels.count("Waspada") / n_obs, 1),
            "Pct_Bahaya": round(100.0 * labels.count("Bahaya") / n_obs, 1),
            "Pct_Sangat_Bahaya": round(100.0 * labels.count("Sangat Bahaya") / n_obs, 1),
        })
    return pd.DataFrame(rows)


# ==============================================================================
# 2. PERHITUNGAN SKOR EXPOSURE BERDASARKAN DURASI & AKTIVITAS
# ==============================================================================

def compute_exposure_scores(df_campus: pd.DataFrame, durasi_jam: float = 2.0) -> pd.DataFrame:
    """Skor Exposure = Skor_Bahaya_Rata2 * Durasi_Jam * Bobot_Aktivitas."""
    rows = []
    for st in STATIONS:
        temps = df_campus[st["Kolom"]].to_numpy()
        hazard_mean = float(np.mean([classify_hazard(t)[0] for t in temps]))
        exposure_score = hazard_mean * durasi_jam * st["Bobot_Akt"]
        rows.append({
            "Lokasi": st["Lokasi"],
            "Aktivitas_Tipikal": st["Aktivitas"],
            "Skor_Bahaya": round(hazard_mean, 2),
            "Durasi_Jam": durasi_jam,
            "Bobot_Aktivitas": st["Bobot_Akt"],
            "Skor_Exposure": round(exposure_score, 2),
        })
    df_exp = pd.DataFrame(rows).sort_values("Skor_Exposure", ascending=False).reset_index(drop=True)
    df_exp["Ranking_Risiko"] = df_exp.index + 1
    return df_exp


# ==============================================================================
# 3. PRIORITAS REKOMENDASI MITIGASI
# ==============================================================================

MITIGASI_MAP = {
    "Jl. Persatuan": {
        "Prioritas": "P1 - Sangat Tinggi",
        "Target_Penurunan_C": "2,0 - 3,0 °C",
        "Rekomendasi_Mitigasi": "Penambahan kanopi pohon peneduh jalur pejalan kaki & penerapan perkerasan ber-albedo tinggi / zona teduh tunggu.",
    },
    "Parkir basement": {
        "Prioritas": "P2 - Tinggi",
        "Target_Penurunan_C": "2,0 - 2,5 °C",
        "Rekomendasi_Mitigasi": "Optimalisasi ventilasi mekanis / exhaust ducting, pembatasan idling kendaraan, dan penandaan zona istirahat berventilasi.",
    },
    "Gedung B FMIPA": {
        "Prioritas": "P3 - Sedang",
        "Target_Penurunan_C": "1,5 - 2,0 °C",
        "Rekomendasi_Mitigasi": "Penambahan tirai/shading selasar semi-terbuka, kipas sirkulasi udara, dan penyediaan titik hidrasi di area tunggu.",
    },
    "Jl. Sains": {
        "Prioritas": "P4 - Rendah-Sedang",
        "Target_Penurunan_C": "0,5 - 1,0 °C",
        "Rekomendasi_Mitigasi": "Pemeliharaan kerapatan kanopi eksisting dan pengalihan rute jalan kaki puncak siang (12.00–15.00 WIB) ke koridor berkanopi.",
    },
    "Dept. IKE (AC)": {
        "Prioritas": "P5 - Terkendali",
        "Target_Penurunan_C": "0,0 - 0,5 °C",
        "Rekomendasi_Mitigasi": "Pemeliharaan rutin filter/setpoint AC (25–26 °C) dan kalibrasi suhu transisi saat mahasiswa masuk dari luar ruangan.",
    },
}


def build_mitigation_priority(df_exposure: pd.DataFrame) -> pd.DataFrame:
    df_p = df_exposure[["Ranking_Risiko", "Lokasi", "Skor_Exposure", "Aktivitas_Tipikal"]].copy()
    df_p["Level_Prioritas"] = df_p["Lokasi"].map(lambda x: MITIGASI_MAP[x]["Prioritas"])
    df_p["Target_Penurunan_Suhu"] = df_p["Lokasi"].map(lambda x: MITIGASI_MAP[x]["Target_Penurunan_C"])
    df_p["Rekomendasi_Mitigasi"] = df_p["Lokasi"].map(lambda x: MITIGASI_MAP[x]["Rekomendasi_Mitigasi"])
    return df_p


# ==============================================================================
# 4. VISUALISASI (2 GRAFIK RINGKAS AKTUARIA)
# ==============================================================================

def generate_plots(df_hazard: pd.DataFrame, df_exposure: pd.DataFrame, durasi_jam: float = 2.0) -> None:
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#cccccc", "axes.linewidth": 0.8})

    # Grafik 1: Distribusi Level Bahaya Suhu per Lokasi
    fig, ax = plt.subplots(figsize=(9.2, 4.8), dpi=180)
    locs_ordered = df_exposure["Lokasi"].tolist()[::-1]
    sub_h = df_hazard.set_index("Lokasi").loc[locs_ordered]

    y_pos = np.arange(len(locs_ordered))
    aman = sub_h["Pct_Aman"].to_numpy()
    waspada = sub_h["Pct_Waspada"].to_numpy()
    bahaya = sub_h["Pct_Bahaya"].to_numpy()
    sangat = sub_h["Pct_Sangat_Bahaya"].to_numpy()

    ax.barh(y_pos, aman, color="#2a9d8f", edgecolor="white", label="Aman (<29°C)")
    ax.barh(y_pos, waspada, left=aman, color="#e9c46a", edgecolor="white", label="Waspada (29–<33°C)")
    ax.barh(y_pos, bahaya, left=aman + waspada, color="#f4a261", edgecolor="white", label="Bahaya (33–<37°C)")
    ax.barh(y_pos, sangat, left=aman + waspada + bahaya, color="#e76f51", edgecolor="white", label="Sangat Bahaya (>=37°C)")

    ax.set_yticks(y_pos)
    ax.set_yticklabels(locs_ordered, fontweight="bold")
    ax.set_xlim(0, 100)
    ax.set_xlabel("Proporsi Jam Kuliah Aktif 08:00–16:00 WIB (%)")
    ax.set_title("Matriks Proporsi Level Bahaya Suhu per Lokasi FMIPA UGM", fontweight="bold", pad=12)
    ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=4, frameon=False)
    plt.tight_layout()
    plt.savefig("aktuaria_01_matriks_level_bahaya.png", bbox_inches="tight")
    plt.close()

    # Grafik 2: Peringkat Skor Exposure
    fig, ax = plt.subplots(figsize=(8.8, 4.6), dpi=180)
    exp_plot = df_exposure.sort_values("Skor_Exposure", ascending=True)
    bar_colors = ["#2a9d8f", "#4c8dd6", "#e9a23b", "#a05bd1", "#e4572e"]

    bars = ax.barh(exp_plot["Lokasi"], exp_plot["Skor_Exposure"], color=bar_colors, edgecolor="black", linewidth=0.8)
    for bar, (_, row) in zip(bars, exp_plot.iterrows()):
        ax.text(
            bar.get_width() + 0.12,
            bar.get_y() + bar.get_height() / 2,
            f"{row['Skor_Exposure']:.2f} (Rank #{row['Ranking_Risiko']})",
            va="center",
            fontsize=8.8,
            fontweight="bold",
        )

    ax.set_xlim(0, max(exp_plot["Skor_Exposure"]) + 1.8)
    ax.set_xlabel(f"Skor Exposure (Durasi {durasi_jam:.1f} Jam x Skor Bahaya x Bobot Aktivitas)")
    ax.set_title("Peringkat Skor Exposure Paparan Panas per Lokasi", fontweight="bold", pad=12)
    ax.grid(axis="x", linestyle="--", alpha=0.45)
    plt.tight_layout()
    plt.savefig("aktuaria_02_skor_exposure_prioritas.png", bbox_inches="tight")
    plt.close()


# ==============================================================================
# 5. EKSEKUSI PIPELINE AKTUARIA
# ==============================================================================

if __name__ == "__main__":
    df_hourly = pd.read_csv("../math/output_math_dataset_lengkap.csv")
    df_campus = df_hourly[(df_hourly["Jam_Int"] >= 8) & (df_hourly["Jam_Int"] <= 16)].copy()

    durasi = 2.0
    df_hazard = build_hazard_matrix(df_campus)
    df_exposure = compute_exposure_scores(df_campus, durasi_jam=durasi)
    df_prioritas = build_mitigation_priority(df_exposure)

    df_hazard.to_csv("output_aktuaria_matriks_bahaya.csv", index=False)
    df_exposure.to_csv("output_aktuaria_skor_exposure.csv", index=False)
    df_prioritas.to_csv("output_aktuaria_prioritas_mitigasi.csv", index=False)

    generate_plots(df_hazard, df_exposure, durasi_jam=durasi)
    print("[SELESAI] 3 CSV dan 2 grafik bidang Aktuaria berhasil dibuat.")
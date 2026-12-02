import json
import re
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")  # <--- Tambahkan 2 baris ini agar tidak memanggil Tcl/Tk GUI
import matplotlib.pyplot as plt


# ==============================================================================
# 1. EKSTRAKSI DATA DARI FILE HTML & REKONSTRUKSI MODEL ANALITIK DIURNAL
# ==============================================================================

def parse_html_data(html_path: str | Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Membaca file HTML 'Peta Panas FMIPA UGM', mengekstrak array meteorologi
    harian (D) serta koordinat spasial titik pengamatan (S).
    """
    html_text = Path(html_path).read_text(encoding="utf-8")

    # Ekstrak array D (50 hari x 9 variabel Open-Meteo)
    match_d = re.search(r"const\s+D\s*=\s*(\[\[.*?\]\])\s*;", html_text, flags=re.DOTALL)
    if not match_d:
        raise ValueError("Array konstanta 'D' tidak ditemukan di dalam file HTML.")
    raw_d = json.loads(match_d.group(1))

    df_daily = pd.DataFrame(
        raw_d,
        columns=[
            "Tanggal",
            "T_Basis_Min_C",
            "T_Basis_Mean_C",
            "T_Basis_Max_C",
            "Kelembapan_RH_Persen",
            "Kecepatan_Angin_kmh",
            "Radiasi_Matahari_MJm2",
            "Suhu_Terasa_Mean_C",
            "Suhu_Terasa_Max_C",
        ],
    )

    # Ekstrak array S (5 titik lokasi beserta koordinat skematik x, y & warna)
    match_s = re.search(r"const\s+S\s*=\s*(\[.*?\])\s*;", html_text, flags=re.DOTALL)
    if not match_s:
        raise ValueError("Array konstanta 'S' tidak ditemukan di dalam file HTML.")

    s_js = match_s.group(1)
    s_json = re.sub(r"([{,]\s*)([a-zA-Z_]\w*)\s*:", r'\1"\2":', s_js).replace("'", '"')
    raw_s = json.loads(s_json)

    df_stations = pd.DataFrame(raw_s).rename(
        columns={"id": "ID_Titik", "n": "Nama_Titik", "x": "X_Peta", "y": "Y_Peta", "c": "Warna_Hex"}
    )
    col_map = {
        "ike": "Dept_IKE_AC_C",
        "sains": "Jl_Sains_C",
        "b": "Gedung_B_FMIPA_C",
        "bs": "Parkir_Basement_C",
        "per": "Jl_Persatuan_C",
    }
    df_stations["Kolom_Data"] = df_stations["ID_Titik"].map(col_map)
    return df_daily, df_stations


def f_diurnal(h: np.ndarray | float) -> np.ndarray | float:
    """
    Fungsi gelombang kosinus sepotong f(h) dalam [0, 1] yang memodelkan
    siklus pemanasan radiatif matahari harian (minimum 05:30, puncak 14:00 WIB).
    """
    h_mod = np.mod(h, 24.0)
    morning_rise = 0.5 * (1.0 - np.cos(np.pi * (h_mod - 5.5) / 8.5))
    afternoon_decay = 0.5 * (1.0 + np.cos(np.pi * np.mod(h_mod - 14.0 + 24.0, 24.0) / 15.5))
    return np.where((h_mod >= 5.5) & (h_mod <= 14.0), morning_rise, afternoon_decay)


def reconstruct_hourly_dataset(df_daily: pd.DataFrame, df_stations: pd.DataFrame) -> pd.DataFrame:
    """
    Merekonstruksi deret waktu suhu per jam (50 hari x 24 jam = 1.200 baris)
    sesuai persamaan analitik spasial-temporal dalam HTML.
    """
    station_ids = df_stations["ID_Titik"].tolist()
    records = []

    for di, row in df_daily.iterrows():
        t_min = row["T_Basis_Min_C"]
        t_mean = row["T_Basis_Mean_C"]
        t_max = row["T_Basis_Max_C"]

        for h in range(24):
            f_h = float(f_diurnal(h))
            f_h_lag2 = float(f_diurnal(h - 2))

            t_basis = t_min + (t_max - t_min) * f_h
            t_basis_lag2 = t_min + (t_max - t_min) * f_h_lag2

            rec = {
                "Tanggal": row["Tanggal"],
                "Jam_Int": h,
                "Jam_WIB": f"{h:02d}:00",
                "Faktor_Diurnal_f": round(f_h, 4),
                "Suhu_Udara_Basis_C": round(t_basis, 1),
                "Kelembapan_RH_Persen": row["Kelembapan_RH_Persen"],
                "Kecepatan_Angin_kmh": row["Kecepatan_Angin_kmh"],
                "Radiasi_Matahari_MJm2": row["Radiasi_Matahari_MJm2"],
                "Suhu_Terasa_Mean_C": row["Suhu_Terasa_Mean_C"],
                "Suhu_Terasa_Max_C": row["Suhu_Terasa_Max_C"],
            }

            for k, sid in enumerate(station_ids):
                noise = 0.25 * np.sin(di * 12.9 + h * 7.3 + k * 3.1)
                if sid == "ike":
                    val = 25.0 + 0.25 * (t_basis - 25.0)
                elif sid == "bs":
                    val = 0.7 * t_basis_lag2 + 0.3 * t_mean + 5.0
                elif sid == "per":
                    val = t_basis + 1.5 + 3.5 * f_h
                elif sid == "b":
                    val = t_basis + 0.3 + 1.0 * f_h
                elif sid == "sains":
                    val = t_basis - 0.8 - 0.7 * f_h
                else:
                    raise KeyError(f"ID titik tidak dikenal: {sid}")

                col_name = df_stations.loc[df_stations["ID_Titik"] == sid, "Kolom_Data"].values[0]
                rec[col_name] = round(val + noise, 1)

            records.append(rec)

    return pd.DataFrame(records)


# ==============================================================================
# 2. PERHITUNGAN STATISTIK SPASIAL, LAJU PEMANASAN, & INTENSITAS UHI
# ==============================================================================

def compute_spatial_and_uhi_metrics(
    df_hourly: pd.DataFrame, df_stations: pd.DataFrame
) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """
    Menghitung ringkasan statistik per titik, laju pemanasan maksimum (dT/dt),
    dan intensitas Urban Heat Island (UHI) per jam.
    """
    all_cols = ["Suhu_Udara_Basis_C"] + df_stations["Kolom_Data"].tolist()
    station_cols = df_stations["Kolom_Data"].tolist()
    outdoor_cols = [c for c in station_cols if c != "Dept_IKE_AC_C"]

    summary_rows = []
    for col in all_cols:
        label = (
            "Basis Udara (Open-Meteo)"
            if col == "Suhu_Udara_Basis_C"
            else df_stations.loc[df_stations["Kolom_Data"] == col, "Nama_Titik"].values[0]
        )
        t_08 = df_hourly.loc[df_hourly["Jam_Int"] == 8, col].mean()
        t_12 = df_hourly.loc[df_hourly["Jam_Int"] == 12, col].mean()
        t_14 = df_hourly.loc[df_hourly["Jam_Int"] == 14, col].mean()
        t_16 = df_hourly.loc[df_hourly["Jam_Int"] == 16, col].mean()
        t_21 = df_hourly.loc[df_hourly["Jam_Int"] == 21, col].mean()

        hourly_profile = df_hourly.groupby("Jam_Int")[col].mean()
        max_heating_rate = hourly_profile.diff().max()

        summary_rows.append(
            {
                "Titik_Pengamatan": label,
                "Kolom": col,
                "Rata2_Harian_C": round(df_hourly[col].mean(), 2),
                "Std_Dev_C": round(df_hourly[col].std(), 2),
                "Min_Absolut_C": round(df_hourly[col].min(), 2),
                "Max_Absolut_C": round(df_hourly[col].max(), 2),
                "Rentang_Diurnal_C": round(df_hourly[col].max() - df_hourly[col].min(), 2),
                "Rata2_08_WIB": round(t_08, 2),
                "Rata2_12_WIB": round(t_12, 2),
                "Rata2_14_WIB": round(t_14, 2),
                "Rata2_16_WIB": round(t_16, 2),
                "Rata2_21_WIB": round(t_21, 2),
                "Lonjakan_08_ke_14_C": round(t_14 - t_08, 2),
                "Laju_Panas_Max_C_per_jam": round(max_heating_rate, 2),
            }
        )
    df_summary = pd.DataFrame(summary_rows)

    # Intensitas UHI per observasi (1.200 titik waktu)
    df_uhi = df_hourly[["Tanggal", "Jam_Int", "Jam_WIB", "Suhu_Udara_Basis_C"]].copy()

    # UHI Total (seluruh titik termasuk ruang ber-AC)
    df_uhi["T_Max_Semua_C"] = df_hourly[station_cols].max(axis=1)
    df_uhi["T_Min_Semua_C"] = df_hourly[station_cols].min(axis=1)
    df_uhi["UHI_Total_C"] = (df_uhi["T_Max_Semua_C"] - df_uhi["T_Min_Semua_C"]).round(2)

    # UHI Outdoor/Semi-Outdoor (murni kontras lingkungan luar ruangan tanpa AC)
    df_uhi["T_Max_Outdoor_C"] = df_hourly[outdoor_cols].max(axis=1)
    df_uhi["T_Min_Outdoor_C"] = df_hourly[outdoor_cols].min(axis=1)
    df_uhi["UHI_Outdoor_C"] = (df_uhi["T_Max_Outdoor_C"] - df_uhi["T_Min_Outdoor_C"]).round(2)

    id_to_name = dict(zip(df_stations["Kolom_Data"], df_stations["Nama_Titik"]))
    df_uhi["Titik_Terpanas"] = df_hourly[outdoor_cols].idxmax(axis=1).map(id_to_name)
    df_uhi["Titik_Terdingin_Outdoor"] = df_hourly[outdoor_cols].idxmin(axis=1).map(id_to_name)

    df_uhi_hourly = (
        df_uhi.groupby(["Jam_Int", "Jam_WIB"], as_index=False)
        .agg(
            Rata2_FMIPA_Outdoor_C=("T_Max_Outdoor_C", lambda s: df_hourly.loc[s.index, outdoor_cols].mean().mean()),
            UHI_Total_Mean_C=("UHI_Total_C", "mean"),
            UHI_Outdoor_Mean_C=("UHI_Outdoor_C", "mean"),
            UHI_Outdoor_Max_C=("UHI_Outdoor_C", "max"),
            Dominan_Terpanas=("Titik_Terpanas", lambda s: s.mode().iloc[0]),
            Dominan_Terdingin=("Titik_Terdingin_Outdoor", lambda s: s.mode().iloc[0]),
        )
        .round(2)
    )

    return df_summary, df_uhi, df_uhi_hourly


# ==============================================================================
# 3. MODEL DISTRIBUSI SPASIAL 2D (INVERSE DISTANCE WEIGHTING / IDW)
# ==============================================================================

def idw_spatial_grid(
    df_hourly: pd.DataFrame,
    df_stations: pd.DataFrame,
    target_hour: int,
    power: float = 2.0,
    nx: int = 140,
    ny: int = 104,
) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Membangun medan suhu kontinu 2D T(x, y) di atas kanvas peta FMIPA UGM
    (700 x 520) menggunakan metode Inverse Distance Weighting (IDW).
    """
    x_grid = np.linspace(0, 700, nx)
    y_grid = np.linspace(0, 520, ny)
    XX, YY = np.meshgrid(x_grid, y_grid)

    xs = df_stations["X_Peta"].to_numpy(dtype=float)
    ys = df_stations["Y_Peta"].to_numpy(dtype=float)
    cols = df_stations["Kolom_Data"].tolist()
    temps = df_hourly.loc[df_hourly["Jam_Int"] == target_hour, cols].mean().to_numpy(dtype=float)

    dx = XX[..., None] - xs[None, None, :]
    dy = YY[..., None] - ys[None, None, :]
    dist_sq = dx**2 + dy**2 + 1e-6  # epsilon mencegah singularitas di titik stasiun

    weights = 1.0 / (dist_sq ** (power / 2.0))
    T_field = np.sum(weights * temps[None, None, :], axis=-1) / np.sum(weights, axis=-1)
    return XX, YY, T_field


# ==============================================================================
# 4. VISUALISASI HASIL MATEMATIKA (3 GRAFIK SIAP PRESENTASI)
# ==============================================================================

def generate_math_visualizations(
    df_hourly: pd.DataFrame,
    df_stations: pd.DataFrame,
    df_summary: pd.DataFrame,
    df_uhi_hourly: pd.DataFrame,
) -> None:
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#cccccc", "axes.linewidth": 0.8})

    # --- GRAFIK 1: Perbandingan Suhu Pagi, Siang, Sore, Malam per Titik ---
    fig, ax = plt.subplots(figsize=(10, 5.2), dpi=180)
    plot_df = df_summary[df_summary["Kolom"] != "Suhu_Udara_Basis_C"].copy()
    x = np.arange(len(plot_df))
    width = 0.20

    jam_specs = [
        ("Rata2_08_WIB", "Pagi (08:00 WIB)", "#4c8dd6"),
        ("Rata2_14_WIB", "Puncak Siang (14:00 WIB)", "#e4572e"),
        ("Rata2_16_WIB", "Sore (16:00 WIB)", "#e9a23b"),
        ("Rata2_21_WIB", "Malam (21:00 WIB)", "#6c5ce7"),
    ]
    for idx, (col, label, color) in enumerate(jam_specs):
        bars = ax.bar(x + (idx - 1.5) * width, plot_df[col], width, label=label, color=color, edgecolor="white")
        for bar in bars:
            h_val = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                h_val + 0.25,
                f"{h_val:.1f}",
                ha="center",
                va="bottom",
                fontsize=8,
                fontweight="bold",
            )

    ax.set_xticks(x)
    ax.set_xticklabels(plot_df["Titik_Pengamatan"], fontweight="bold")
    ax.set_ylabel("Suhu Rata-rata (°C)")
    ax.set_ylim(20, 41.5)
    ax.set_title("Perbandingan Profil Suhu Rata-rata per Titik FMIPA UGM (50 Hari Pengamatan)", fontweight="bold", pad=12)
    ax.grid(axis="y", linestyle="--", alpha=0.45)
    ax.legend(frameon=True, ncol=2, loc="upper left")
    plt.tight_layout()
    plt.savefig("math_01_perbandingan_suhu_titik.png")
    plt.close()

    # --- GRAFIK 2: Kurva Diurnal 24 Jam & Intensitas UHI per Jam ---
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10.5, 7.6), dpi=180, sharex=True)
    hours = np.arange(24)

    basis_24 = df_hourly.groupby("Jam_Int")["Suhu_Udara_Basis_C"].mean()
    ax1.plot(hours, basis_24, linestyle="--", color="#555555", linewidth=1.8, label="Suhu Basis Open-Meteo")

    for _, st in df_stations.iterrows():
        prof = df_hourly.groupby("Jam_Int")[st["Kolom_Data"]].mean()
        ax1.plot(hours, prof, marker="o", markersize=4, linewidth=2.2, color=st["Warna_Hex"], label=st["Nama_Titik"])

    ax1.set_ylabel("Suhu Rata-rata (°C)")
    ax1.set_title("Dinamika Siklus Diurnal 24 Jam & Intensitas Urban Heat Island (UHI) FMIPA UGM", fontweight="bold", pad=10)
    ax1.grid(True, linestyle="--", alpha=0.45)
    ax1.legend(loc="upper left", ncol=3, fontsize=8.8)

    ax2.plot(
        hours,
        df_uhi_hourly["UHI_Total_Mean_C"],
        marker="s",
        markersize=4.5,
        linewidth=2.2,
        color="#2a9d8f",
        label="UHI Total (Termasuk Ruang AC Dept. IKE)",
    )
    ax2.plot(
        hours,
        df_uhi_hourly["UHI_Outdoor_Mean_C"],
        marker="o",
        markersize=4.5,
        linewidth=2.2,
        color="#d62828",
        label="UHI Lingkungan Outdoor (Tanpa Ruang AC)",
    )
    ax2.fill_between(hours, df_uhi_hourly["UHI_Outdoor_Mean_C"], color="#d62828", alpha=0.12)

    ax2.set_xticks(hours)
    ax2.set_xticklabels([f"{h:02d}:00" for h in hours], rotation=45)
    ax2.set_xlabel("Waktu Pengamatan (WIB)")
    ax2.set_ylabel("Intensitas UHI (°C)")
    ax2.grid(True, linestyle="--", alpha=0.45)
    ax2.legend(loc="upper left", fontsize=9)
    plt.tight_layout()
    plt.savefig("math_02_kurva_diurnal_dan_uhi.png")
    plt.close()

    # --- GRAFIK 3: Kontur Distribusi Spasial 2D (Interpolasi IDW) ---
    fig, axes = plt.subplots(2, 2, figsize=(11.5, 8.2), dpi=180)
    panel_hours = [
        (8, "Pagi (08:00 WIB) — Fase Pemanasan Awal"),
        (14, "Siang (14:00 WIB) — Puncak Radiasi & Hotspot Jl. Persatuan"),
        (16, "Sore (16:00 WIB) — Akumulasi Panas Parkir Basement"),
        (21, "Malam (21:00 WIB) — Retensi Panas & Thermal Lag"),
    ]
    label_offsets = {
        "ike": (-22, 10),
        "sains": (0, -25),
        "b": (0, 10),
        "bs": (0, -25),
        "per": (0, 10),
    }

    for ax, (hr, title) in zip(axes.flat, panel_hours):
        XX, YY, T_field = idw_spatial_grid(df_hourly, df_stations, target_hour=hr, power=2.0)
        cf = ax.contourf(XX, YY, T_field, levels=np.linspace(24, 38, 29), cmap="YlOrRd", extend="both")
        cs = ax.contour(XX, YY, T_field, levels=np.arange(25, 39, 1), colors="black", linewidths=0.45, alpha=0.55)
        ax.clabel(cs, inline=True, fontsize=7.5, fmt="%.0f°")

        t_now = df_hourly.loc[df_hourly["Jam_Int"] == hr, df_stations["Kolom_Data"].tolist()].mean()
        for _, st in df_stations.iterrows():
            val = t_now[st["Kolom_Data"]]
            ax.scatter(st["X_Peta"], st["Y_Peta"], s=70, color="#1d2320", edgecolor="white", linewidth=1.3, zorder=5)
            ax.annotate(
                f"{st['Nama_Titik']}\n({val:.1f}°C)",
                (st["X_Peta"], st["Y_Peta"]),
                textcoords="offset points",
                xytext=label_offsets[st["ID_Titik"]],
                ha="center",
                fontsize=7.8,
                fontweight="bold",
                bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#bbbbbb", alpha=0.9),
            )

        ax.set_xlim(0, 700)
        ax.set_ylim(520, 0)  # Orientasi koordinat Y SVG (atas ke bawah)
        ax.set_title(title, fontsize=9.8, fontweight="bold")
        ax.set_xlabel("Koordinat Spasial X (unit peta)")
        ax.set_ylabel("Koordinat Spasial Y (unit peta)")

    cbar_ax = fig.add_axes([0.92, 0.15, 0.018, 0.7])
    fig.colorbar(cf, cax=cbar_ax, label="Suhu Interpolasi Spasial IDW (°C)")
    fig.suptitle("Model Distribusi Spasial Suhu 2D FMIPA UGM (Interpolasi IDW dari HTML)", fontsize=12.5, fontweight="bold", y=0.98)
    plt.subplots_adjust(left=0.07, right=0.89, top=0.90, bottom=0.08, wspace=0.22, hspace=0.28)
    plt.savefig("math_03_model_spasial_idw_2d.png")
    plt.close()


# ==============================================================================
# 5. EKSEKUSI PIPELINE BIDANG MATEMATIKA
# ==============================================================================

if __name__ == "__main__":
    HTML_FILE = "peta_panas_fmipa.html"

    # 1. Ekstrak & rekonstruksi dataset lengkap dari HTML
    df_daily, df_stations = parse_html_data(HTML_FILE)
    df_hourly = reconstruct_hourly_dataset(df_daily, df_stations)

    # 2. Hitung statistik spasial & intensitas UHI
    df_summary, df_uhi, df_uhi_hourly = compute_spatial_and_uhi_metrics(df_hourly, df_stations)

    print("=== TABEL 1: RINGKASAN STATISTIK & LAJU PEMANASAN PER TITIK ===")
    print(df_summary.drop(columns=["Kolom"]).to_string(index=False))

    print("\n=== TABEL 2: INTENSITAS URBAN HEAT ISLAND (UHI) PADA JAM KUNCI ===")
    jam_kunci = [5, 8, 12, 14, 16, 21]
    print(df_uhi_hourly[df_uhi_hourly["Jam_Int"].isin(jam_kunci)].to_string(index=False))

    # 3. Ekspor output data untuk Statistika, Aktuaria, & Computer Science
    df_hourly.to_csv("output_math_dataset_lengkap.csv", index=False)
    df_summary.to_csv("output_math_ringkasan_titik.csv", index=False)
    df_uhi_hourly.to_csv("output_math_profil_uhi_per_jam.csv", index=False)

    # Ekspor grid spasial 2D jam 14:00 WIB untuk divisualisasikan tim Computer Science
    XX14, YY14, T14 = idw_spatial_grid(df_hourly, df_stations, target_hour=14)
    pd.DataFrame(
        {"X_Peta": XX14.ravel(), "Y_Peta": YY14.ravel(), "Suhu_IDW_14WIB_C": T14.ravel().round(2)}
    ).to_csv("output_math_grid_spasial_14wib_untuk_CS.csv", index=False)

    # 4. Buat 3 grafik visualisasi utama
    generate_math_visualizations(df_hourly, df_stations, df_summary, df_uhi_hourly)
    print("\n[SELESAI] Seluruh tabel CSV dan 3 grafik bidang Matematika berhasil dibuat.")
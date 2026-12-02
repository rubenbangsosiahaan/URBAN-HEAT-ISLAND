import matplotlib
matplotlib.use("Agg")  # Backend non-GUI agar aman di Windows

from pathlib import Path
from itertools import combinations
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats


# ==============================================================================
# 1. PEMUATAN DATASET & METADATA LOKASI
# ==============================================================================

STATION_META = [
    {"Kolom": "Dept_IKE_AC_C", "Lokasi": "Dept. IKE (AC)", "Permukaan": "Ruang Ber-AC", "Vegetasi_Persen": np.nan, "Warna": "#2a9d8f"},
    {"Kolom": "Jl_Sains_C", "Lokasi": "Jl. Sains", "Permukaan": "Koridor Hijau (Kanopi)", "Vegetasi_Persen": 65.0, "Warna": "#4c8dd6"},
    {"Kolom": "Gedung_B_FMIPA_C", "Lokasi": "Gedung B FMIPA", "Permukaan": "Semi-Terbuka", "Vegetasi_Persen": 20.0, "Warna": "#e9a23b"},
    {"Kolom": "Parkir_Basement_C", "Lokasi": "Parkir basement", "Permukaan": "Beton Tertutup", "Vegetasi_Persen": 0.0, "Warna": "#a05bd1"},
    {"Kolom": "Jl_Persatuan_C", "Lokasi": "Jl. Persatuan", "Permukaan": "Aspal Terbuka", "Vegetasi_Persen": 5.0, "Warna": "#e4572e"},
]


def load_data(csv_path: str | Path = "../math/output_math_dataset_lengkap.csv") -> tuple[pd.DataFrame, pd.DataFrame]:
    df_hourly = pd.read_csv(csv_path)
    df_campus = df_hourly[(df_hourly["Jam_Int"] >= 8) & (df_hourly["Jam_Int"] <= 16)].copy()
    df_peak14 = df_hourly[df_hourly["Jam_Int"] == 14].copy().reset_index(drop=True)
    return df_campus, df_peak14


# ==============================================================================
# 2. MATRIKS KORELASI PEARSON (CUACA AKTUAL HTML VS SUHU PUNCAK LOKASI)
# ==============================================================================

def compute_correlation_matrix(df_peak14: pd.DataFrame) -> pd.DataFrame:
    corr_cols = [
        "Radiasi_Matahari_MJm2",
        "Kelembapan_RH_Persen",
        "Kecepatan_Angin_kmh",
        "Suhu_Terasa_Max_C",
        "Suhu_Udara_Basis_C",
        "Jl_Persatuan_C",
        "Parkir_Basement_C",
        "Gedung_B_FMIPA_C",
        "Jl_Sains_C",
        "Dept_IKE_AC_C",
    ]
    corr_labels = [
        "Radiasi Matahari",
        "Kelembapan (RH)",
        "Kecepatan Angin",
        "Suhu Terasa Maks",
        "Basis Udara",
        "Jl. Persatuan",
        "Parkir basement",
        "Gedung B FMIPA",
        "Jl. Sains",
        "Dept. IKE (AC)",
    ]
    corr_mat = df_peak14[corr_cols].corr(method="pearson").round(4)
    corr_mat.index = corr_labels
    corr_mat.columns = corr_labels
    return corr_mat


# ==============================================================================
# 3. REGRESI LINEAR SEDERHANA (CUACA & TUTUPAN VEGETASI VS SUHU PUNCAK)
# ==============================================================================

def run_simple_regressions(df_peak14: pd.DataFrame, df_campus: pd.DataFrame) -> tuple[pd.DataFrame, dict, dict]:
    # Regresi 1: Kelembapan Udara (%) -> Suhu Puncak Jl. Persatuan (n = 50 hari)
    res_rh = stats.linregress(df_peak14["Kelembapan_RH_Persen"], df_peak14["Jl_Persatuan_C"])
    reg_rh_summary = {
        "Prediktor": "Kelembapan Relatif (%)",
        "Target": "Suhu Puncak Jl. Persatuan (°C)",
        "Intersep": round(res_rh.intercept, 4),
        "Slope": round(res_rh.slope, 4),
        "Pearson_r": round(res_rh.rvalue, 4),
        "R_squared": round(res_rh.rvalue ** 2, 4),
        "p_value": round(res_rh.pvalue, 6),
    }

    # Regresi 2: Tutupan Vegetasi (%) -> Suhu Puncak 4 Lokasi Non-AC
    outdoor_meta = [m for m in STATION_META if not np.isnan(m["Vegetasi_Persen"])]
    veg_rows = []
    for m in outdoor_meta:
        veg_rows.append(
            {
                "Lokasi": m["Lokasi"],
                "Jenis_Permukaan": m["Permukaan"],
                "Tutupan_Vegetasi_Persen": m["Vegetasi_Persen"],
                "Suhu_Puncak_14WIB_Mean_C": round(df_peak14[m["Kolom"]].mean(), 2),
                "Suhu_Puncak_14WIB_SD_C": round(df_peak14[m["Kolom"]].std(ddof=1), 2),
                "Suhu_Jam_Kuliah_Mean_C": round(df_campus[m["Kolom"]].mean(), 2),
            }
        )
    df_veg = pd.DataFrame(veg_rows)

    res_veg = stats.linregress(df_veg["Tutupan_Vegetasi_Persen"], df_veg["Suhu_Puncak_14WIB_Mean_C"])
    reg_veg_summary = {
        "Prediktor": "Tutupan Vegetasi (%)",
        "Target": "Rata-rata Suhu Puncak 14:00 WIB (°C)",
        "Intersep": round(res_veg.intercept, 4),
        "Slope_per_1Persen": round(res_veg.slope, 4),
        "Efek_per_10Persen": round(res_veg.slope * 10.0, 4),
        "Pearson_r": round(res_veg.rvalue, 4),
        "R_squared": round(res_veg.rvalue ** 2, 4),
        "p_value": round(res_veg.pvalue, 4),
    }
    return df_veg, reg_rh_summary, reg_veg_summary


# ==============================================================================
# 4. UJI BEDA RATA-RATA ANTAR-JENIS PERMUKAAN (ONE-WAY ANOVA & TUKEY HSD)
# ==============================================================================

def run_surface_anova(df_campus: pd.DataFrame) -> tuple[pd.DataFrame, dict, pd.DataFrame]:
    groups = [df_campus[m["Kolom"]].to_numpy() for m in STATION_META]
    names = [m["Lokasi"] for m in STATION_META]

    desc_rows = []
    for m in STATION_META:
        arr = df_campus[m["Kolom"]].to_numpy()
        desc_rows.append(
            {
                "Lokasi": m["Lokasi"],
                "Jenis_Permukaan": m["Permukaan"],
                "n_Observasi": len(arr),
                "Mean_Suhu_C": round(np.mean(arr), 2),
                "SD_Suhu_C": round(np.std(arr, ddof=1), 2),
                "Min_C": round(np.min(arr), 2),
                "Max_C": round(np.max(arr), 2),
            }
        )
    df_desc = pd.DataFrame(desc_rows)

    f_stat, p_anova = stats.f_oneway(*groups)
    grand_mean = np.mean(np.concatenate(groups))
    ss_between = sum(len(g) * (np.mean(g) - grand_mean) ** 2 for g in groups)
    ss_total = sum(np.sum((g - grand_mean) ** 2) for g in groups)
    eta_sq = ss_between / ss_total

    anova_summary = {
        "F_statistik": round(f_stat, 4),
        "df_between": len(groups) - 1,
        "df_within": sum(len(g) for g in groups) - len(groups),
        "p_value": round(p_anova, 8),
        "Eta_squared": round(eta_sq, 4),
    }

    tukey_res = stats.tukey_hsd(*groups)
    ci_tukey = tukey_res.confidence_interval(confidence_level=0.95)
    tukey_rows = []
    for i, j in combinations(range(len(groups)), 2):
        diff_mean = np.mean(groups[i]) - np.mean(groups[j])
        p_val = float(tukey_res.pvalue[i, j])
        tukey_rows.append(
            {
                "Permukaan_A": names[i],
                "Permukaan_B": names[j],
                "Selisih_Mean_C": round(diff_mean, 2),
                "CI_95_Bawah": round(float(ci_tukey.low[i, j]), 2),
                "CI_95_Atas": round(float(ci_tukey.high[i, j]), 2),
                "p_Tukey_HSD": round(p_val, 6),
                "Signifikan": "Ya (p < 0.001)" if p_val < 0.001 else ("Ya (p < 0.05)" if p_val < 0.05 else "Tidak"),
            }
        )
    df_tukey = pd.DataFrame(tukey_rows)
    return df_desc, anova_summary, df_tukey


# ==============================================================================
# 5. VISUALISASI (3 GRAFIK UTAMA)
# ==============================================================================

def generate_all_plots(
    corr_mat: pd.DataFrame,
    df_peak14: pd.DataFrame,
    df_veg: pd.DataFrame,
    reg_rh: dict,
    reg_veg: dict,
    df_campus: pd.DataFrame,
    anova_summary: dict,
) -> None:
    plt.rcParams.update({"font.size": 10, "axes.edgecolor": "#cccccc", "axes.linewidth": 0.8})

    # --- GRAFIK 1: Heatmap Matriks Korelasi Pearson ---
    fig, ax = plt.subplots(figsize=(9.5, 7.6), dpi=180)
    mask = np.triu(np.ones_like(corr_mat, dtype=bool), k=1)
    sns.heatmap(
        corr_mat,
        mask=mask,
        annot=True,
        fmt=".2f",
        cmap="RdBu_r",
        vmin=-1,
        vmax=1,
        center=0,
        square=True,
        linewidths=0.6,
        cbar_kws={"shrink": 0.78, "label": "Koefisien Korelasi Pearson (r)"},
        ax=ax,
    )
    ax.set_title("Matriks Korelasi Pearson: Parameter Cuaca Open-Meteo vs Suhu Puncak (14:00 WIB)", fontweight="bold", pad=14)
    plt.xticks(rotation=35, ha="right")
    plt.yticks(rotation=0)
    plt.tight_layout()
    plt.savefig("stat_01_heatmap_korelasi_meteorologi.png")
    plt.close()

    # --- GRAFIK 2: Regresi Linear 2 Panel (Kelembapan & Tutupan Vegetasi) ---
    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5.1), dpi=180)

    sns.regplot(
        data=df_peak14,
        x="Kelembapan_RH_Persen",
        y="Jl_Persatuan_C",
        scatter_kws={"alpha": 0.75, "s": 48, "color": "#e4572e", "edgecolor": "white"},
        line_kws={"color": "#1d2320", "linewidth": 2.2, "label": f"Slope = {reg_rh['Slope']:.2f}°C / +1% RH"},
        ax=ax1,
    )
    ax1.set_xlabel("Kelembapan Relatif Harian RH (%) — Data HTML", fontweight="bold")
    ax1.set_ylabel("Suhu Puncak Jl. Persatuan 14:00 WIB (°C)")
    ax1.set_title(
        f"Regresi Kelembapan Udara vs Suhu Puncak\n(r = {reg_rh['Pearson_r']:.2f}, R² = {reg_rh['R_squared']:.2f}, p < 0.0001)",
        fontweight="bold",
    )
    ax1.grid(True, linestyle="--", alpha=0.45)
    ax1.legend(loc="upper right")

    sns.regplot(
        data=df_veg,
        x="Tutupan_Vegetasi_Persen",
        y="Suhu_Puncak_14WIB_Mean_C",
        scatter_kws={"s": 90, "color": "#2a9d8f", "edgecolor": "black", "zorder": 5},
        line_kws={"color": "#d62828", "linewidth": 2.2, "label": f"Slope = {reg_veg['Efek_per_10Persen']:.2f}°C / +10% Vegetasi"},
        ax=ax2,
    )
    offsets = {
        "Parkir basement": (8, -4),
        "Jl. Persatuan": (8, 5),
        "Gedung B FMIPA": (8, 4),
        "Jl. Sains": (-12, 10),
    }
    for _, r in df_veg.iterrows():
        ox, oy = offsets.get(r["Lokasi"], (6, 6))
        ax2.annotate(
            f"{r['Lokasi']}\n({r['Tutupan_Vegetasi_Persen']:.0f}%, {r['Suhu_Puncak_14WIB_Mean_C']:.1f}°C)",
            (r["Tutupan_Vegetasi_Persen"], r["Suhu_Puncak_14WIB_Mean_C"]),
            textcoords="offset points",
            xytext=(ox, oy),
            ha="right" if r["Lokasi"] == "Jl. Sains" else "left",
            fontsize=8.3,
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.2", fc="white", ec="#cccccc", alpha=0.9),
        )
    ax2.set_xlim(-8, 78)
    ax2.set_ylim(29.0, 39.5)
    ax2.set_xlabel("Tutupan Vegetasi / Kanopi (%)", fontweight="bold")
    ax2.set_ylabel("Rata-rata Suhu Puncak 14:00 WIB (°C)")
    ax2.set_title(
        f"Regresi Tutupan Vegetasi vs Suhu Puncak (Non-AC)\n(r = {reg_veg['Pearson_r']:.2f}, R² = {reg_veg['R_squared']:.2f}, p = {reg_veg['p_value']:.4f})",
        fontweight="bold",
    )
    ax2.grid(True, linestyle="--", alpha=0.45)
    ax2.legend(loc="upper right")

    plt.tight_layout()
    plt.savefig("stat_02_regresi_linear_cuaca_vegetasi.png")
    plt.close()

    # --- GRAFIK 3: Uji Beda Rata-Rata Suhu Antar-Jenis Permukaan (One-Way ANOVA) ---
    order_locs = ["Dept. IKE (AC)", "Jl. Sains", "Gedung B FMIPA", "Parkir basement", "Jl. Persatuan"]
    col_order = ["Dept_IKE_AC_C", "Jl_Sains_C", "Gedung_B_FMIPA_C", "Parkir_Basement_C", "Jl_Persatuan_C"]
    colors = ["#2a9d8f", "#4c8dd6", "#e9a23b", "#a05bd1", "#e4572e"]

    means = [df_campus[c].mean() for c in col_order]
    sds = [df_campus[c].std(ddof=1) for c in col_order]

    fig, ax = plt.subplots(figsize=(9.5, 5.2), dpi=180)
    x_pos = np.arange(len(order_locs))
    ax.bar(
        x_pos,
        means,
        yerr=sds,
        color=colors,
        width=0.52,
        edgecolor="black",
        linewidth=0.8,
        capsize=6,
        error_kw={"elinewidth": 1.3, "ecolor": "#222222"},
    )
    for idx, (m_val, s_val) in enumerate(zip(means, sds)):
        ax.text(
            idx,
            m_val + s_val + 0.55,
            f"{m_val:.2f}°C\n(±{s_val:.2f})",
            ha="center",
            va="bottom",
            fontsize=8.5,
            fontweight="bold",
            bbox=dict(boxstyle="round,pad=0.2", fc="#f8f9fa", ec="#cccccc"),
        )
    ax.set_xticks(x_pos)
    ax.set_xticklabels(order_locs)
    ax.set_ylim(0, 43.5)
    ax.set_xlabel("Lokasi & Jenis Permukaan di Kawasan FMIPA UGM", fontweight="bold")
    ax.set_ylabel("Rata-rata Suhu Jam Kuliah 08:00–16:00 WIB (°C)")
    ax.set_title(
        f"Uji Beda Rata-Rata Suhu Antar-Jenis Permukaan (One-Way ANOVA)\n"
        f"F({anova_summary['df_between']}, {anova_summary['df_within']}) = {anova_summary['F_statistik']:.2f} "
        f"| p < 0.0001 | Eta² = {anova_summary['Eta_squared']:.2%}",
        fontweight="bold",
        pad=12,
    )
    ax.grid(axis="y", linestyle="--", alpha=0.45)
    plt.tight_layout()
    plt.savefig("stat_03_anova_rata_rata_permukaan.png")
    plt.close()


# ==============================================================================
# 6. EKSEKUSI PIPELINE STATISTIKA
# ==============================================================================

if __name__ == "__main__":
    df_campus, df_peak14 = load_data("../math/output_math_dataset_lengkap.csv")

    corr_mat = compute_correlation_matrix(df_peak14)
    df_veg, reg_rh, reg_veg = run_simple_regressions(df_peak14, df_campus)
    df_desc, anova_summary, df_tukey = run_surface_anova(df_campus)

    print("=== 1. RINGKASAN REGRESI LINEAR SEDERHANA ===")
    print("Regresi Kelembapan vs Suhu:", reg_rh)
    print("Regresi Vegetasi vs Suhu:", reg_veg)

    print("\n=== 2. RINGKASAN ONE-WAY ANOVA ANTAR-PERMUKAAN ===")
    print(df_desc.to_string(index=False))
    print("Hasil ANOVA:", anova_summary)

    corr_mat.to_csv("output_stat_matriks_korelasi.csv")
    df_veg.to_csv("output_stat_regresi_vegetasi.csv", index=False)
    df_desc.to_csv("output_stat_deskriptif_permukaan.csv", index=False)
    df_tukey.to_csv("output_stat_anova_tukey_permukaan.csv", index=False)

    generate_all_plots(corr_mat, df_peak14, df_veg, reg_rh, reg_veg, df_campus, anova_summary)
    print("\n[SELESAI] 4 tabel CSV dan 3 grafik bidang Statistika berhasil dibuat.")
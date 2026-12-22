# ==========================================================
# DASHBOARD AKADEMIK MAHASISWA INTERAKTIF DENGAN STREAMLIT
# cara menjalankan (dari folder project, venv aktif):
#     streamlit run app.py
# ==========================================================

# ---------- 1. IMPORT LIBRARY ----------
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


# ---------- 2. PENGATURAN HALAMAN ----------
st.set_page_config(
    page_title="Dashboard Akademik Mahasiswa",
    page_icon="🎓",
    layout="wide",
)

# warna yang dipakai konsisten di semua grafik
WARNA_UTAMA = "#2E6FD8"
WARNA_KEDUA = "#1B9E77"


# ---------- 3. FUNGSI BANTU ----------
def rapikan_grafik(fig):
    """Pengaturan tampilan yang sama untuk semua grafik."""
    fig.update_layout(
        separators=",.",
        margin=dict(l=10, r=10, t=50, b=10),
        legend_title_text="",
        hoverlabel=dict(font_size=13),
    )
    return fig


# ---------- 4. MEMBACA DATA (DENGAN CACHE) ----------
@st.cache_data
def load_data():
    path = Path(__file__).parent / "Data" / "students_bersih_2.csv"
    df = pd.read_csv(path)
    # kolom turunan kategori IPK untuk memperkaya analisis
    df["Predikat_IPK"] = df["GPA"].apply(
        lambda x: "Cumlaude (≥ 3.50)" if x >= 3.50 else ("Sangat Memuaskan (3.00-3.49)" if x >= 3.00 else "Memuaskan (< 3.00)")
    )
    return df


df = load_data()


# ---------- 5. SIDEBAR: FILTER ----------
st.sidebar.header("🔎 Filter Data")

# 5a. filter rentang tahun kelulusan
thn_min = int(df["GraduationYear"].min())
thn_max = int(df["GraduationYear"].max())
pilih_tahun = st.sidebar.slider(
    "Rentang Tahun Kelulusan",
    min_value=thn_min,
    max_value=thn_max,
    value=(thn_min, thn_max),
)

# 5b. filter rentang usia
usia_min = int(df["Age"].min())
usia_max = int(df["Age"].max())
pilih_usia = st.sidebar.slider(
    "Rentang Usia Mahasiswa",
    min_value=usia_min,
    max_value=usia_max,
    value=(usia_min, usia_max),
)

# 5c. filter kategori (pilihan ganda)
semua_jurusan = sorted(df["Department"].unique())
pilih_jurusan = st.sidebar.multiselect("Jurusan (Department)", semua_jurusan, default=semua_jurusan)

semua_predikat = sorted(df["Predikat_IPK"].unique())
pilih_predikat = st.sidebar.multiselect("Predikat IPK", semua_predikat, default=semua_predikat)

st.sidebar.caption("Sumber: students_bersih_2.csv")


# ---------- 6. MENERAPKAN FILTER ----------
df_filter = df[
    (df["GraduationYear"].between(pilih_tahun[0], pilih_tahun[1]))
    & (df["Age"].between(pilih_usia[0], pilih_usia[1]))
    & (df["Department"].isin(pilih_jurusan))
    & (df["Predikat_IPK"].isin(pilih_predikat))
]

if df_filter.empty:
    st.warning("Tidak ada data untuk kombinasi filter ini. Silakan ubah filter di sidebar.")
    st.stop()


# ---------- 7. JUDUL ----------
st.title("🎓 Dashboard Analisis Akademik Mahasiswa")
st.caption(
    f"Tahun Lulus {pilih_tahun[0]} s.d. {pilih_tahun[1]} · "
    f"{len(df_filter):,} dari {len(df):,} mahasiswa ditampilkan".replace(",", ".")
)


# ---------- 8. KARTU KPI ----------
total_mahasiswa = df_filter["StudentID"].nunique()
rata_ipk = df_filter["GPA"].mean()
ipk_tertinggi = df_filter["GPA"].max()
rata_usia = df_filter["Age"].mean()
rasio_cumlaude = (df_filter["GPA"] >= 3.50).mean() * 100

k1, k2, k3, k4, k5 = st.columns(5)
k1.metric("Total Mahasiswa", f"{total_mahasiswa:,} Orang".replace(",", "."))
k2.metric("Rata-rata IPK", f"{rata_ipk:.2f}".replace(".", ","))
k3.metric("IPK Tertinggi", f"{ipk_tertinggi:.2f}".replace(".", ","))
k4.metric("Rata-rata Usia", f"{rata_usia:.1f} Thn".replace(".", ","))
k5.metric("Rasio Cumlaude", f"{rasio_cumlaude:.1f}%".replace(".", ","))

st.divider()


# ---------- 9. TAB HALAMAN ----------
tab1, tab2, tab3 = st.tabs(
    ["📈 Tren Kelulusan & Jurusan", "🏆 Performa IPK & Peringkat", "📄 Data"]
)

# ===== TAB 1: TREN KELULUSAN & JURUSAN =====
with tab1:
    # grafik garis tren kelulusan per tahun
    # grafik garis tren kelulusan per tahun (dibandingkan per jurusan)
    tren = (
        df_filter.groupby(["GraduationYear", "Department"], as_index=False)["StudentID"].count()
        .rename(columns={
            "GraduationYear": "Tahun Lulus",
            "Department": "Jurusan",
            "StudentID": "Jumlah Lulusan",
        })
    )
    fig_tren = px.line(
        tren,
        x="Tahun Lulus",
        y="Jumlah Lulusan",
        color="Jurusan",
        markers=True,
        title="Perbandingan Proyeksi Jumlah Lulusan per Jurusan (2024–2030)",
    )
    fig_tren.update_xaxes(dtick=1)
    st.plotly_chart(rapikan_grafik(fig_tren), use_container_width=True)
    
    kiri, kanan = st.columns(2)

    # bar horizontal jumlah mahasiswa per jurusan
    with kiri:
        per_jurusan = (
            df_filter.groupby("Department", as_index=False)["StudentID"].count()
            .rename(columns={"StudentID": "Jumlah"})
            .sort_values("Jumlah")
        )
        fig_jurusan = px.bar(
            per_jurusan, x="Jumlah", y="Department", orientation="h",
            title="Jumlah Mahasiswa per Jurusan", text="Jumlah",
            labels={"Jumlah": "Jumlah Mahasiswa", "Department": ""},
            color_discrete_sequence=[WARNA_UTAMA],
        )
        st.plotly_chart(rapikan_grafik(fig_jurusan), use_container_width=True)

    # heatmap pivot table: jumlah mahasiswa (jurusan x tahun lulus)
    with kanan:
        pivot_jumlah = pd.pivot_table(
            df_filter, index="Department", columns="GraduationYear",
            values="StudentID", aggfunc="count", fill_value=0,
        )
        fig_heat_jml = px.imshow(
            pivot_jumlah, text_auto=True, aspect="auto",
            color_continuous_scale="Blues",
            title="Jumlah Mahasiswa: Jurusan × Tahun Lulus (Pivot)",
            labels={"x": "Tahun Lulus", "y": "", "color": "Mahasiswa"},
        )
        st.plotly_chart(rapikan_grafik(fig_heat_jml), use_container_width=True)

# ===== TAB 2: PERFORMA IPK & PERINGKAT =====
with tab2:
    kiri, kanan = st.columns(2)

    # bar rata-rata IPK per jurusan
    with kiri:
        ipk_jurusan = (
            df_filter.groupby("Department", as_index=False)["GPA"].mean()
            .sort_values("GPA")
        )
        ipk_jurusan["label"] = ipk_jurusan["GPA"].round(2).astype(str)
        fig_ipk_jur = px.bar(
            ipk_jurusan, x="GPA", y="Department", orientation="h",
            title="Rata-rata IPK per Jurusan", text="label",
            labels={"GPA": "Rata-rata IPK", "Department": ""},
            color_discrete_sequence=[WARNA_KEDUA],
        )
        st.plotly_chart(rapikan_grafik(fig_ipk_jur), use_container_width=True)

    # pie chart porsi predikat IPK
    with kanan:
        per_predikat = df_filter["Predikat_IPK"].value_counts().reset_index()
        per_predikat.columns = ["Predikat_IPK", "Jumlah"]
        fig_predikat = px.pie(
            per_predikat, names="Predikat_IPK", values="Jumlah", hole=0.5,
            title="Porsi Mahasiswa per Predikat IPK",
        )
        st.plotly_chart(rapikan_grafik(fig_predikat), use_container_width=True)

    # heatmap pivot table: rata-rata IPK (jurusan x tahun lulus)
    pivot_ipk = pd.pivot_table(
        df_filter, index="Department", columns="GraduationYear",
        values="GPA", aggfunc="mean",
    ).round(2)
    fig_heat_ipk = px.imshow(
        pivot_ipk, text_auto=True, aspect="auto",
        color_continuous_scale="Teal",
        title="Peta Panas Rata-rata IPK: Jurusan × Tahun Lulus (Pivot)",
        labels={"x": "Tahun Lulus", "y": "", "color": "Rata-rata IPK"},
    )
    st.plotly_chart(rapikan_grafik(fig_heat_ipk), use_container_width=True)

    # slider & tabel top N mahasiswa berprestasi
    n_top = st.slider("Tampilkan berapa mahasiswa IPK tertinggi?", 3, 20, 10)
    top_mhs = (
        df_filter[["StudentID", "Name", "Department", "Age", "GPA", "GraduationYear"]]
        .nlargest(n_top, "GPA")
    )
    st.subheader(f"Top {n_top} Mahasiswa dengan IPK Tertinggi")
    st.dataframe(top_mhs, hide_index=True, use_container_width=True)

# ===== TAB 3: DATA =====
with tab3:
    st.subheader("Data Mahasiswa (sesuai filter)")
    kolom_tampil = [
        "StudentID", "Name", "Age", "Email", "Department",
        "GPA", "Predikat_IPK", "GraduationYear",
    ]
    st.dataframe(
        df_filter[kolom_tampil].sort_values("GPA", ascending=False),
        hide_index=True,
        use_container_width=True,
    )

    # tombol unduh data hasil filter
    csv = df_filter.to_csv(index=False).encode("utf-8")
    st.download_button(
        "⬇️ Unduh data (CSV)",
        data=csv,
        file_name="data_mahasiswa_terfilter.csv",
        mime="text/csv",
    )


# ---------- 10. INSIGHT OTOMATIS ----------
st.divider()
st.subheader("💡 Insight Singkat")

jurusan_terbanyak = df_filter.groupby("Department")["StudentID"].count().idxmax()
jurusan_ipk_tertinggi = df_filter.groupby("Department")["GPA"].mean().idxmax()
tahun_lulus_terbanyak = df_filter.groupby("GraduationYear")["StudentID"].count().idxmax()

st.markdown(
    f"""
- Jurusan dengan jumlah mahasiswa terbanyak: **{jurusan_terbanyak}**.
- Jurusan dengan rata-rata IPK tertinggi: **{jurusan_ipk_tertinggi}**.
- Tahun dengan proyeksi lulusan terbanyak: **{tahun_lulus_terbanyak}**.
"""
)
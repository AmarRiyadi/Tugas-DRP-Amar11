#import library yang dibutuhkan
import pandas as pd
from pathlib import Path

# ==============================================================================
# TUJUAN DASHBOARD:
# Menampilkan ringkasan profil akademik mahasiswa (jumlah mahasiswa, rata-rata IPK,
# rata-rata usia, dan persentase mahasiswa berprestasi/cumlaude >= 3.50),
# perbandingan performa antar jurusan (Department), serta tren & pertumbuhan
# kelulusan mahasiswa per tahun (GraduationYear).
# ==============================================================================

# 1. PERSIAPAN DATA
# Membaca data bersih tahap akhir dari folder Data
df = pd.read_csv(Path("Data") / "students_bersih_2.csv")

# Folder tujuan penyimpanan seluruh tabel hasil analisis (CSV)
folder_output = Path("file_data_analisis")
folder_output.mkdir(exist_ok=True)

print("Ukuran data:", df.shape)
print("Tipe data kolom:\n", df.dtypes)

# 2. PEMETAAN KOLOM
# - Waktu     : GraduationYear (tahun kelulusan untuk melihat tren per tahun)
# - Angka     : GPA, Age (untuk dihitung total, rata-rata, min/max)
# - Kategori  : Department (jurusan untuk pengelompokan / groupby)
# - Identitas : StudentID, Name, Email (data unik untuk menghitung jumlah mahasiswa)

# 3. KOLOM TURUNAN
# Membuat kolom periode dari GraduationYear & kategori predikat IPK
df["Tahun_Lulus"] = df["GraduationYear"]
df["Status_Cumlaude"] = df["GPA"] >= 3.50

# 4. PERHITUNGAN KPI UTAMA (5 KPI)
total_mahasiswa = df["StudentID"].nunique()
rata2_gpa = df["GPA"].mean()
rata2_usia = df["Age"].mean()
jumlah_cumlaude = df["Status_Cumlaude"].sum()
persen_cumlaude = jumlah_cumlaude / total_mahasiswa

kpi_df = pd.DataFrame([
    {"KPI": "Total Mahasiswa Unik", "Nilai": total_mahasiswa, "Format": f"{total_mahasiswa:,}"},
    {"KPI": "Rata-rata GPA (IPK)", "Nilai": round(rata2_gpa, 2), "Format": f"{rata2_gpa:.2f}"},
    {"KPI": "Rata-rata Usia (Tahun)", "Nilai": round(rata2_usia, 1), "Format": f"{rata2_usia:.1f}"},
    {"KPI": "Jumlah Mahasiswa GPA >= 3.50", "Nilai": int(jumlah_cumlaude), "Format": f"{int(jumlah_cumlaude):,}"},
    {"KPI": "Persentase GPA >= 3.50", "Nilai": round(persen_cumlaude * 100, 1), "Format": f"{persen_cumlaude:.1%}"}
])
kpi_df.to_csv(folder_output / "01_kpi_utama.csv", index=False)

print("\n=== KPI UTAMA ===")
print(kpi_df.to_string(index=False))

# 5. PENGELOMPOKAN (GROUPING) PER JURUSAN (DEPARTMENT)
# Menghitung total mahasiswa, total GPA, rata-rata GPA, dan rata-rata usia per jurusan
per_jurusan = (
    df.groupby("Department", as_index=False)
    .agg(
        jumlah_mahasiswa=("StudentID", "nunique"),
        total_gpa=("GPA", "sum"),
        rata2_gpa=("GPA", "mean"),
        rata2_usia=("Age", "mean")
    )
    .sort_values("jumlah_mahasiswa", ascending=False)
)
per_jurusan["rata2_gpa"] = per_jurusan["rata2_gpa"].round(2)
per_jurusan["rata2_usia"] = per_jurusan["rata2_usia"].round(1)
per_jurusan.to_csv(folder_output / "02_ringkasan_per_department.csv", index=False)

print("\n=== RINGKASAN PER DEPARTMENT ===")
print(per_jurusan.to_string(index=False))

# Tabel silang (Pivot Table): Rata-rata GPA per Department & Tahun Lulus
pivot_jurusan_tahun = df.pivot_table(
    index="Department",
    columns="Tahun_Lulus",
    values="GPA",
    aggfunc="mean"
).round(2).reset_index()
pivot_jurusan_tahun.to_csv(folder_output / "03_pivot_gpa_department_tahun.csv", index=False)

# 6. ANALISIS TREN, PERTUMBUHAN & PERINGKAT
# a. Tren & Pertumbuhan jumlah lulusan per tahun (GraduationYear)
tren_tahun = (
    df.groupby("Tahun_Lulus", as_index=False)
    .agg(
        jumlah_mahasiswa=("StudentID", "nunique"),
        rata2_gpa=("GPA", "mean")
    )
    .sort_values("Tahun_Lulus")
)
tren_tahun["rata2_gpa"] = tren_tahun["rata2_gpa"].round(2)
tren_tahun["pertumbuhan_lulusan_pct"] = (tren_tahun["jumlah_mahasiswa"].pct_change() * 100).round(1)
tren_tahun.to_csv(folder_output / "04_tren_pertumbuhan_tahunan.csv", index=False)

periode_tertinggi = tren_tahun.loc[tren_tahun["jumlah_mahasiswa"].idxmax()]
print(f"\nPeriode lulusan tertinggi: Tahun {int(periode_tertinggi['Tahun_Lulus'])} ({int(periode_tertinggi['jumlah_mahasiswa'])} mahasiswa)")

# b. Porsi tiap jurusan (proporsi & persentase)
porsi_jurusan = (
    df["Department"]
    .value_counts(normalize=True)
    .mul(100)
    .round(1)
    .reset_index()
)
porsi_jurusan.columns = ["Department", "porsi_persen"]
porsi_jurusan.to_csv(folder_output / "05_porsi_department.csv", index=False)

# c. Peringkat Top 5 Mahasiswa dengan GPA tertinggi
top5_mahasiswa = (
    df.nlargest(5, "GPA")[["StudentID", "Name", "Department", "GPA", "GraduationYear"]]
)
top5_mahasiswa.to_csv(folder_output / "06_top5_mahasiswa_gpa.csv", index=False)

print("\n=== TOP 5 MAHASISWA GPA TERTINGGI ===")
print(top5_mahasiswa.to_string(index=False))
print("\nSemua hasil analisis berhasil disimpan ke folder 'file_data_analisis'!")
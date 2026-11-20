import pandas as pd

#membaca dataset
df = pd.read_csv("students.csv")

print("--- 1. ukuran dan sampel data --- ")
print("shape:", df.shape)
print(df.head())

#Cek kesehatan data
print("--- 2. info dan missing values ---")
df.info()
print("jumlah missing values per kolom: ")
print(df.isna().sum())

#cek data duplikat dan spasi berlebih
print("\n=== 3. CEK DUPLIKAT & SPASI BERLEBIH ===")
print("Jumlah baris duplikat          :", df.duplicated().sum())
print("Jumlah StudentID duplikat      :", df["StudentID"].duplicated().sum())
print("Spasi berlebih pada Name       :", df["Name"].str.contains(r"^\s+|\s+$|\s{2,}", regex=True).sum())
print("Spasi berlebih pada Department :", df["Department"].str.contains(r"^\s+|\s+$|\s{2,}", regex=True).sum())

# 4. Proses pembersihan & standardisasi penulisan
df_clean = df.dropna().drop_duplicates().copy()

df_clean["Name"] = df_clean["Name"].str.strip().str.replace(r"\s+", " ", regex=True).str.title()
df_clean["Department"] = df_clean["Department"].str.strip().str.replace(r"\s+", " ", regex=True).str.title()
df_clean["Email"] = df_clean["Email"].str.strip().str.lower()

# 5. Cek hasil akhir (sebaran kategori & statistik numerik)
print("\n=== 4. SEBARAN JURUSAN & STATISTIK NUMERIK ===")
print(df_clean["Department"].value_counts())
print("\nStatistik Numerik:")
print(df_clean[["Age", "GPA", "GraduationYear"]].describe())

# 6. Simpan hasil pembersihan
df_clean.to_csv("students_clean.csv", index=False)
print(f"\nSelesai! ({len(df)} baris awal -> {len(df_clean)} baris bersih tersimpan di 'students_clean.csv')")
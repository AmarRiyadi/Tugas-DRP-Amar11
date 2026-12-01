#Import library yang dibutuhkan
import pandas as pd

from pathlib import Path

#Membaca data mentah 
df = pd.read_csv(Path("Data") / "students.csv" )

# cek duplikat data & missing values
jumlah_duplikat_data = df.duplicated().sum()
jumlah_data_kosong = df.isna().sum().sum()
print(f"jumlah duplikat data = {jumlah_duplikat_data}")
print(f"jumlah data kosong   = {jumlah_data_kosong}")
print()

# menghapus duplikat data & data kosong
df = df.dropna().drop_duplicates()

# validasi duplikat data setelah pembersihan
jumlah_duplikat_data = df.duplicated().sum()
print(f"jumlah data duplikat setelah dilakukan drop_duplicates = {jumlah_duplikat_data}")
print()

# simpan hasil tahap 1 ke folder data
df.to_csv(Path("Data") / "students_bersih_1.csv", index=False)

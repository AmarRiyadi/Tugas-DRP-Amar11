# import library yang dibutuhkan
import pandas as pd
from pathlib import Path

# membaca data
df = pd.read_csv(Path("Data") / "students_bersih_1.csv")

# standarisasi penulisan teks
df["Name"] = df["Name"].str.strip().str.title()
df["Department"] = df["Department"].str.strip().str.title()
df["Email"] = df["Email"].str.strip().str.lower()

# simpan hasil
df.to_csv(Path("Data") / "students_bersih_2.csv", index=False)
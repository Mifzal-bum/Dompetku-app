import os
import pandas as pd
import streamlit as st

st.title("💸 Catatan Pengeluaran Harian")

FILE_DATA = "pengeluaran.csv"

# Bikin file penyimpanan kalau belum ada
if not os.path.exists(FILE_DATA):
    df_awal = pd.DataFrame(
        columns=["Tanggal", "Kategori", "Keterangan", "Jumlah"]
    )
    df_awal.to_csv(FILE_DATA, index=False)

# Form input di halaman web
with st.form("form_pengeluaran", clear_on_submit=True):
    tanggal = st.date_input("Tanggal")
    kategori = st.selectbox(
        "Kategori", ["Makan & Minum", "Transportasi", "Belanja", "Lainnya"]
    )
    keterangan = st.text_input("Keterangan (contoh: Kopi susu)")
    jumlah = st.number_input("Jumlah (Rp)", min_value=0, step=1000)

    submit = st.form_submit_button("Simpan Catatan")

    if submit and jumlah > 0:
        data_baru = pd.DataFrame(
            [[tanggal, kategori, keterangan, jumlah]],
            columns=["Tanggal", "Kategori", "Keterangan", "Jumlah"],
        )
        data_baru.to_csv(FILE_DATA, mode="a", header=False, index=False)
        st.success("Catatan berhasil disimpan!")

# Baca dan tampilkan data
df = pd.read_csv(FILE_DATA)

if not df.empty:
    st.subheader("📊 Ringkasan Pengeluaran")
    total = df["Jumlah"].sum()
    st.metric(label="Total Keluar", value=f"Rp {total:,.0f}")

    # Grafik per kategori
    grafik = df.groupby("Kategori")["Jumlah"].sum()
    st.bar_chart(grafik)

    # Tabel riwayat
    st.subheader("📝 Riwayat Transaksi")
    st.dataframe(df, width="stretch")
else:
    st.info("Belum ada catatan pengeluaran. Yuk mulai input di atas!")


import pandas as pd
import streamlit as st
from streamlit_gsheets import GSheetsConnection

st.set_page_config(
    page_title="DompetKu - Catatan Keuangan", page_icon="💰", layout="wide"
)

# --- SISTEM KUNCI PASSWORD ---
if "sudah_login" not in st.session_state:
    st.session_state["sudah_login"] = False

if not st.session_state["sudah_login"]:
    st.title("🔒 DompetKu Terkunci")
    st.write("Masukkan password untuk mengakses catatan keuangan.")

    with st.form("form_login"):
        pwd_input = st.text_input("Password", type="password")
        masuk = st.form_submit_button("Buka DompetKu")

        if masuk:
            if pwd_input == st.secrets["app_password"]:
                st.session_state["sudah_login"] = True
                st.rerun()
            else:
                st.error("❌ Password salah, coba lagi!")

    st.stop()  # Menghentikan kode di bawahnya sebelum login berhasil

# --- HALAMAN UTAMA (SETELAH LOGIN) ---
st.title("💰 DompetKu: Catatan Pemasukan & Pengeluaran")

conn = st.connection("gsheets", type=GSheetsConnection)


def ambil_data():
    return conn.read(worksheet="Sheet1", ttl=0).dropna(how="all")


df = ambil_data()

# --- SIDEBAR: FORM INPUT & LOGOUT ---
with st.sidebar:
    st.header("➕ Tambah Transaksi Baru")
    with st.form("form_transaksi", clear_on_submit=True):
        tanggal = st.date_input("Tanggal")
        tipe = st.radio(
            "Jenis Transaksi", ["Pengeluaran", "Pemasukan"], horizontal=True
        )
        kategori = st.selectbox(
            "Kategori",
            [
                "Makan & Minum",
                "Transportasi",
                "Belanja & Hiburan",
                "Tagihan",
                "Gaji / Uang Saku",
                "Bonus / Lainnya",
            ],
        )
        keterangan = st.text_input("Keterangan")
        jumlah = st.number_input("Nominal (Rp)", min_value=0, step=1000)

        submit = st.form_submit_button(
            "Simpan Transaksi", use_container_width=True
        )

        if submit and jumlah > 0:
            data_baru = pd.DataFrame(
                [[str(tanggal), tipe, kategori, keterangan, jumlah]],
                columns=[
                    "Tanggal",
                    "Tipe",
                    "Kategori",
                    "Keterangan",
                    "Jumlah",
                ],
            )
            df_update = pd.concat([df, data_baru], ignore_index=True)
            conn.update(worksheet="Sheet1", data=df_update)
            st.success("Tersimpan ke Google Sheets!")
            st.rerun()

    st.divider()
    if st.button("🚪 Kunci / Logout", use_container_width=True):
        st.session_state["sudah_login"] = False
        st.rerun()

# --- AREA UTAMA ---
if not df.empty:
    df["Jumlah"] = pd.to_numeric(df["Jumlah"], errors="coerce").fillna(0)
    df["Tanggal_dt"] = pd.to_datetime(df["Tanggal"])
    df["Bulan"] = df["Tanggal_dt"].dt.strftime("%Y-%m")

    daftar_bulan = ["Semua Bulan"] + sorted(
        df["Bulan"].unique().tolist(), reverse=True
    )
    pilihan_bulan = st.selectbox("📅 Filter Periode Bulan:", daftar_bulan)

    df_tampil = (
        df[df["Bulan"] == pilihan_bulan].copy()
        if pilihan_bulan != "Semua Bulan"
        else df.copy()
    )

    total_masuk = df_tampil[df_tampil["Tipe"] == "Pemasukan"]["Jumlah"].sum()
    total_keluar = df_tampil[df_tampil["Tipe"] == "Pengeluaran"]["Jumlah"].sum()
    sisa_saldo = total_masuk - total_keluar

    col1, col2, col3 = st.columns(3)
    col1.metric("💵 Total Pemasukan", f"Rp {total_masuk:,.0f}")
    col2.metric("💸 Total Pengeluaran", f"Rp {total_keluar:,.0f}")
    col3.metric(
        "💳 Sisa Saldo",
        f"Rp {sisa_saldo:,.0f}",
        delta=f"Rp {sisa_saldo:,.0f}",
    )

    st.divider()
    kiri, kanan = st.columns([1, 1.3])

    with kiri:
        st.subheader("📊 Grafik Pengeluaran")
        df_keluar = df_tampil[df_tampil["Tipe"] == "Pengeluaran"]
        if not df_keluar.empty:
            st.bar_chart(
                df_keluar.groupby("Kategori")["Jumlah"].sum(), color="#ff4b4b"
            )
        else:
            st.info("Belum ada data pengeluaran di periode ini.")

    with kanan:
        st.subheader("📝 Riwayat Transaksi")
        tabel_bersih = df_tampil[
            ["Tanggal", "Tipe", "Kategori", "Keterangan", "Jumlah"]
        ]
        st.dataframe(tabel_bersih, width="stretch", hide_index=True)

        if st.button("🗑️ Hapus Transaksi Terakhir"):
            df_hapus = df.iloc[:-1][
                ["Tanggal", "Tipe", "Kategori", "Keterangan", "Jumlah"]
            ]
            conn.update(worksheet="Sheet1", data=df_hapus)
            st.warning("Transaksi terakhir dihapus!")
            st.rerun()
else:
    st.info(
        "👈 Belum ada data nih! Tambahin transaksi lewat menu sebelah kiri."
    )

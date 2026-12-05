import streamlit as st
import pandas as pd
import psycopg

st.set_page_config(
    page_title="Sistem Peternakan Ayam",
    page_icon="🐔",
    layout="wide"
)

st.title("🐔 Sistem Informasi Manajemen Peternakan Ayam Petelur")
st.caption("Peternakan Simulasi | Deli Serdang, Sumatera Utara")
st.divider()


# Koneksi ke database Neon
def get_data(sql):
    with psycopg.connect(st.secrets["NEON_DATABASE_URL"]) as conn:
        with conn.cursor() as cur:
            cur.execute(sql)
            rows = cur.fetchall()
            columns = [desc.name for desc in cur.description]
    return pd.DataFrame(rows, columns=columns)


# Menu navigasi
menu = st.sidebar.selectbox(
    "Pilih Menu",
    [
        "Dashboard",
        "Data Kandang",
        "Data Ayam",
        "Data Pakan",
        "Pemberian Pakan",
        "Produksi Telur",
        "Data Pelanggan",
        "Penjualan",
        "Pengeluaran"
    ]
)


try:
    if menu == "Dashboard":
        st.header("Dashboard Peternakan")

        ayam = get_data("""
            SELECT COALESCE(SUM(jumlah_ayam), 0) AS total
            FROM ayam
        """).iloc[0, 0]

        kandang = get_data("""
            SELECT COUNT(*) AS total
            FROM kandang
        """).iloc[0, 0]

        telur = get_data("""
            SELECT COALESCE(SUM(telur_baik), 0) AS total
            FROM produksi_telur
        """).iloc[0, 0]

        penjualan = get_data("""
            SELECT COALESCE(SUM(total_harga), 0) AS total
            FROM penjualan
        """).iloc[0, 0]

        col1, col2, col3, col4 = st.columns(4)

        col1.metric("Total Ayam", f"{ayam:,} ekor")
        col2.metric("Jumlah Kandang", f"{kandang} kandang")
        col3.metric("Telur Baik", f"{telur:,} butir")
        col4.metric("Total Penjualan", f"Rp {penjualan:,.0f}")

        st.divider()
        st.subheader("Grafik Produksi Telur")

        produksi = get_data("""
            SELECT tanggal, SUM(telur_baik) AS telur_baik
            FROM produksi_telur
            GROUP BY tanggal
            ORDER BY tanggal
        """)

        st.line_chart(
            produksi.set_index("tanggal")["telur_baik"]
        )

        st.subheader("Ringkasan Produksi per Kandang")

        ringkasan = get_data("""
            SELECT k.nama_kandang,
                   SUM(p.telur_baik) AS telur_baik,
                   SUM(p.telur_rusak) AS telur_rusak
            FROM produksi_telur p
            JOIN kandang k ON p.id_kandang = k.id_kandang
            GROUP BY k.nama_kandang
            ORDER BY k.nama_kandang
        """)

        st.dataframe(ringkasan, use_container_width=True)


    elif menu == "Data Kandang":
        st.header("Data Kandang")
        st.dataframe(get_data("SELECT * FROM kandang"),
                     use_container_width=True)

    elif menu == "Data Ayam":
        st.header("Data Ayam")
        st.dataframe(get_data("""
            SELECT a.*, k.nama_kandang
            FROM ayam a
            JOIN kandang k ON a.id_kandang = k.id_kandang
            ORDER BY a.id_ayam
        """), use_container_width=True)

    elif menu == "Data Pakan":
        st.header("Data Pakan")
        st.dataframe(get_data("SELECT * FROM pakan"),
                     use_container_width=True)

    elif menu == "Pemberian Pakan":
        st.header("Riwayat Pemberian Pakan")
        st.dataframe(get_data("""
            SELECT pp.*, k.nama_kandang, p.nama_pakan
            FROM pemberian_pakan pp
            JOIN kandang k ON pp.id_kandang = k.id_kandang
            JOIN pakan p ON pp.id_pakan = p.id_pakan
            ORDER BY pp.tanggal
        """), use_container_width=True)

    elif menu == "Produksi Telur":
        st.header("Data Produksi Telur")
        st.dataframe(get_data("""
            SELECT p.*, k.nama_kandang
            FROM produksi_telur p
            JOIN kandang k ON p.id_kandang = k.id_kandang
            ORDER BY p.tanggal
        """), use_container_width=True)

    elif menu == "Data Pelanggan":
        st.header("Data Pelanggan")
        st.dataframe(get_data("SELECT * FROM pelanggan"),
                     use_container_width=True)

    elif menu == "Penjualan":
        st.header("Data Penjualan")
        st.dataframe(get_data("""
            SELECT p.*, pl.nama_pelanggan
            FROM penjualan p
            JOIN pelanggan pl ON p.id_pelanggan = pl.id_pelanggan
            ORDER BY p.tanggal
        """), use_container_width=True)

    elif menu == "Pengeluaran":
        st.header("Data Pengeluaran")
        st.dataframe(get_data("""
            SELECT * FROM pengeluaran
            ORDER BY tanggal
        """), use_container_width=True)

except Exception as e:
    st.error("Terjadi kesalahan saat mengakses database.")
    st.code(str(e))

st.sidebar.divider()
st.sidebar.caption("Sistem Informasi Peternakan Ayam Petelur")
st.sidebar.caption("Periode: November 2026")

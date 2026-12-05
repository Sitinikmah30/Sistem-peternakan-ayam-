import streamlit as st
import pandas as pd
import psycopg

st.set_page_config(
    page_title="Farm Management System",
    page_icon="🐔",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================
# STYLE
# =========================

st.markdown("""
<style>
.stApp {
    background-color: #F4F7F9;
}
[data-testid="stSidebar"] {
    background-color: #172B3A;
}
[data-testid="stSidebar"] * {
    color: white !important;
}
.main-title {
    font-size: 30px;
    font-weight: 800;
    color: #172B3A;
}
.subtitle {
    color: #718096;
    font-size: 14px;
}
.metric-card {
    background: white;
    padding: 20px;
    border-radius: 14px;
    border: 1px solid #E4EAF0;
}
</style>
""", unsafe_allow_html=True)


# =========================
# DATABASE
# =========================

def get_data(sql, params=None):
    with psycopg.connect(st.secrets["NEON_DATABASE_URL"]) as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            rows = cur.fetchall()
            columns = [desc.name for desc in cur.description]
    return pd.DataFrame(rows, columns=columns)


# =========================
# SIDEBAR
# =========================

st.sidebar.title("🐔 FARM MANAGEMENT")
st.sidebar.caption("Sistem Informasi Peternakan")
st.sidebar.divider()

menu = st.sidebar.radio(
    "MENU UTAMA",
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

st.sidebar.divider()
st.sidebar.caption("Lokasi: Deli Serdang")
st.sidebar.caption("Periode: November 2026")


# =========================
# HEADER
# =========================

st.markdown(
    '<div class="main-title">Sistem Informasi Manajemen Peternakan</div>',
    unsafe_allow_html=True
)
st.markdown(
    '<div class="subtitle">Pengelolaan data operasional peternakan ayam petelur</div>',
    unsafe_allow_html=True
)
st.divider()


# =========================
# DASHBOARD
# =========================

try:

    if menu == "Dashboard":

        st.subheader("📊 Dashboard Utama")

        ayam = get_data("""
            SELECT COALESCE(SUM(jumlah_ayam),0) AS total
            FROM ayam
        """).iloc[0, 0]

        kandang = get_data("""
            SELECT COUNT(*) AS total
            FROM kandang
        """).iloc[0, 0]

        telur = get_data("""
            SELECT COALESCE(SUM(telur_baik),0) AS total
            FROM produksi_telur
        """).iloc[0, 0]

        penjualan = get_data("""
            SELECT COALESCE(SUM(total_harga),0) AS total
            FROM penjualan
        """).iloc[0, 0]

        c1, c2, c3, c4 = st.columns(4)

        c1.metric("🐔 Total Ayam", f"{ayam:,} ekor")
        c2.metric("🏠 Jumlah Kandang", f"{kandang}")
        c3.metric("🥚 Telur Baik", f"{telur:,} butir")
        c4.metric("💰 Penjualan", f"Rp {penjualan:,.0f}")

        st.divider()

        left, right = st.columns(2)

        with left:
            st.markdown("### 📈 Produksi Telur Harian")

            produksi = get_data("""
                SELECT tanggal,
                       SUM(telur_baik) AS telur_baik,
                       SUM(telur_rusak) AS telur_rusak
                FROM produksi_telur
                GROUP BY tanggal
                ORDER BY tanggal
            """)

            produksi["tanggal"] = pd.to_datetime(produksi["tanggal"])
            st.line_chart(
                produksi.set_index("tanggal")[
                    ["telur_baik", "telur_rusak"]
                ]
            )

        with right:
            st.markdown("### 🏠 Produksi per Kandang")

            kandang_data = get_data("""
                SELECT k.nama_kandang,
                       SUM(p.telur_baik) AS telur_baik
                FROM produksi_telur p
                JOIN kandang k
                ON p.id_kandang = k.id_kandang
                GROUP BY k.nama_kandang
                ORDER BY k.nama_kandang
            """)

            st.bar_chart(
                kandang_data.set_index("nama_kandang")
            )

        st.divider()

        st.markdown("### 💰 Ringkasan Keuangan")

        keuangan = get_data("""
            SELECT
                (SELECT COALESCE(SUM(total_harga),0)
                 FROM penjualan) AS total_penjualan,
                (SELECT COALESCE(SUM(jumlah),0)
                 FROM pengeluaran) AS total_pengeluaran
        """)

        total_masuk = float(keuangan.iloc[0]["total_penjualan"])
        total_keluar = float(keuangan.iloc[0]["total_pengeluaran"])

        k1, k2, k3 = st.columns(3)
        k1.metric("Total Pendapatan", f"Rp {total_masuk:,.0f}")
        k2.metric("Total Pengeluaran", f"Rp {total_keluar:,.0f}")
        k3.metric("Selisih Pendapatan", f"Rp {total_masuk-total_keluar:,.0f}")


    elif menu == "Data Kandang":
        st.subheader("🏠 Data Kandang")
        df = get_data("SELECT * FROM kandang ORDER BY id_kandang")
        st.dataframe(df, use_container_width=True, hide_index=True)

    elif menu == "Data Ayam":
        st.subheader("🐔 Data Ayam")
        df = get_data("""
            SELECT a.*, k.nama_kandang
            FROM ayam a
            JOIN kandang k ON a.id_kandang=k.id_kandang
            ORDER BY a.id_ayam
        """)
        st.dataframe(df, use_container_width=True, hide_index=True)

    elif menu == "Data Pakan":
        st.subheader("🌽 Data Pakan")
        df = get_data("SELECT * FROM pakan ORDER BY id_pakan")
        st.dataframe(df, use_container_width=True, hide_index=True)

    elif menu == "Pemberian Pakan":
        st.subheader("🌾 Riwayat Pemberian Pakan")
        df = get_data("""
            SELECT pp.*, k.nama_kandang, p.nama_pakan
            FROM pemberian_pakan pp
            JOIN kandang k ON pp.id_kandang=k.id_kandang
            JOIN pakan p ON pp.id_pakan=p.id_pakan
            ORDER BY pp.tanggal
        """)
        st.dataframe(df, use_container_width=True, hide_index=True)

    elif menu == "Produksi Telur":
        st.subheader("🥚 Data Produksi Telur")
        df = get_data("""
            SELECT p.*, k.nama_kandang
            FROM produksi_telur p
            JOIN kandang k ON p.id_kandang=k.id_kandang
            ORDER BY p.tanggal
        """)
        st.dataframe(df, use_container_width=True, hide_index=True)

    elif menu == "Data Pelanggan":
        st.subheader("👥 Data Pelanggan")
        df = get_data("SELECT * FROM pelanggan ORDER BY id_pelanggan")
        st.dataframe(df, use_container_width=True, hide_index=True)

    elif menu == "Penjualan":
        st.subheader("💰 Data Penjualan")
        df = get_data("""
            SELECT p.*, pl.nama_pelanggan
            FROM penjualan p
            JOIN pelanggan pl ON p.id_pelanggan=pl.id_pelanggan
            ORDER BY p.tanggal
        """)
        st.dataframe(df, use_container_width=True, hide_index=True)

    elif menu == "Pengeluaran":
        st.subheader("💳 Data Pengeluaran")
        df = get_data("""
            SELECT * FROM pengeluaran
            ORDER BY tanggal
        """)
        st.dataframe(df, use_container_width=True, hide_index=True)

except Exception as e:
    st.error("Terjadi kesalahan saat mengambil data.")
    st.code(str(e))

st.divider()
st.caption("Farm Management System | PostgreSQL + Streamlit")
st.divider()
st.subheader("📥 Download Laporan Data Peternakan")

menu_download = st.selectbox(
    "Pilih data yang ingin diunduh",
    [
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

query_download = {
    "Data Kandang": "SELECT * FROM kandang",
    "Data Ayam": "SELECT * FROM ayam",
    "Data Pakan": "SELECT * FROM pakan",
    "Pemberian Pakan": "SELECT * FROM pemberian_pakan",
    "Produksi Telur": "SELECT * FROM produksi_telur",
    "Data Pelanggan": "SELECT * FROM pelanggan",
    "Penjualan": "SELECT * FROM penjualan",
    "Pengeluaran": "SELECT * FROM pengeluaran"
}

df_download = get_data(query_download[menu_download])

nama_file = menu_download.lower().replace(" ", "_")

col1, col2 = st.columns(2)

with col1:
    st.download_button(
        label="📄 Download CSV",
        data=df_download.to_csv(index=False).encode("utf-8"),
        file_name=f"{nama_file}.csv",
        mime="text/csv"
    )

with col2:
    import io

    buffer = io.BytesIO()
    with pd.ExcelWriter(buffer, engine="openpyxl") as writer:
        df_download.to_excel(writer, index=False, sheet_name="Laporan")

    st.download_button(
        label="📊 Download Excel",
        data=buffer.getvalue(),
        file_name=f"{nama_file}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
    )

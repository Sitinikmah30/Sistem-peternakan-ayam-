import streamlit as st
import pandas as pd
import psycopg
import io

# ==========================================
# 1. KONFIGURASI APLIKASI
# ==========================================

st.set_page_config(
    page_title="Poultry Farm Management",
    page_icon="🐔",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. DESAIN PREMIUM DARK
# ==========================================

st.markdown("""
<style>
.stApp {
    background: #0B1220;
    color: #F1F5F9;
}

[data-testid="stSidebar"] {
    background: #111C2E;
    border-right: 1px solid #25344A;
}

[data-testid="stSidebar"] * {
    color: #E2E8F0;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
}

h1, h2, h3 {
    color: #F8FAFC;
    font-weight: 700;
}

p, label {
    color: #CBD5E1;
}

.metric-card {
    background: linear-gradient(135deg, #17263B, #132D32);
    border: 1px solid #294653;
    border-radius: 16px;
    padding: 22px;
    min-height: 130px;
}

.metric-label {
    color: #AAB9CA;
    font-size: 13px;
}

.metric-value {
    color: #FFFFFF;
    font-size: 29px;
    font-weight: 800;
    margin-top: 8px;
}

.metric-icon {
    font-size: 23px;
}

.section-card {
    background: #111C2E;
    border: 1px solid #25344A;
    border-radius: 15px;
    padding: 20px;
    margin-bottom: 15px;
}

.stButton > button {
    background: #0D9488;
    color: white;
    border: none;
    border-radius: 9px;
    font-weight: 600;
}

.stButton > button:hover {
    background: #0F766E;
    color: white;
}

[data-testid="stDataFrame"] {
    border: 1px solid #25344A;
    border-radius: 10px;
}

</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. KONEKSI DATABASE NEON
# ==========================================

def get_data(sql, params=None):
    with psycopg.connect(
        st.secrets["NEON_DATABASE_URL"]
    ) as conn:
        with conn.cursor() as cur:
            cur.execute(sql, params or ())
            rows = cur.fetchall()
            columns = [desc.name for desc in cur.description]

    return pd.DataFrame(rows, columns=columns)


# ==========================================
# 4. HEADER SIDEBAR
# ==========================================

with st.sidebar:
    st.markdown("""
    <div style="padding:12px 0 25px 0;">
        <div style="font-size:35px;">🐔</div>
        <div style="font-size:20px;font-weight:800;color:white;">
            POULTRY FARM
        </div>
        <div style="font-size:10px;letter-spacing:2px;color:#94A3B8;">
            MANAGEMENT SYSTEM
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    menu = st.radio(
        "MAIN MENU",
        [
            "🏠 Dashboard",
            "🏡 Data Kandang",
            "🐔 Data Ayam",
            "🌾 Data Pakan",
            "🍽️ Pemberian Pakan",
            "🥚 Produksi Telur",
            "👥 Data Pelanggan",
            "💰 Penjualan",
            "📊 Pengeluaran",
            "📥 Laporan"
        ]
    )

    st.divider()

    st.caption("DATABASE STATUS")
    st.success("Neon PostgreSQL")

    st.caption("PERIODE DATA")
    st.write("November 2026")


# ==========================================
# 5. JUDUL HALAMAN
# ==========================================

st.markdown("""
<div style="margin-bottom:25px;">
    <div style="color:#2DD4BF;font-size:12px;
    letter-spacing:2px;font-weight:700;">
        FARM MANAGEMENT OVERVIEW
    </div>
    <h1 style="margin:5px 0;">Poultry Dashboard</h1>
    <p style="color:#94A3B8;">
        Sistem Informasi Manajemen Peternakan Ayam Petelur
    </p>
</div>
""", unsafe_allow_html=True)


# ==========================================
# 6. DASHBOARD UTAMA
# ==========================================

if menu == "🏠 Dashboard":

    kandang = get_data(
        "SELECT COUNT(*) AS total FROM kandang"
    )

    ayam = get_data(
        "SELECT COALESCE(SUM(jumlah_ayam),0) AS total FROM ayam"
    )

    produksi = get_data("""
        SELECT
        COALESCE(SUM(telur_baik),0) AS baik,
        COALESCE(SUM(telur_rusak),0) AS rusak
        FROM produksi_telur
    """)

    penjualan = get_data("""
        SELECT COALESCE(SUM(total_harga),0) AS total
        FROM penjualan
    """)

    pengeluaran = get_data("""
        SELECT COALESCE(SUM(jumlah),0) AS total
        FROM pengeluaran
    """)

    total_kandang = int(kandang.iloc[0]["total"])
    total_ayam = int(ayam.iloc[0]["total"])
    telur_baik = int(produksi.iloc[0]["baik"])
    telur_rusak = int(produksi.iloc[0]["rusak"])
    total_penjualan = float(penjualan.iloc[0]["total"])
    total_pengeluaran = float(pengeluaran.iloc[0]["total"])
    laba = total_penjualan - total_pengeluaran

    def rupiah(nilai):
        return "Rp " + f"{nilai:,.0f}".replace(",", ".")

    st.subheader("Overview Statistics")

    c1, c2, c3, c4 = st.columns(4)

    metrics = [
        (c1, "🐔", "TOTAL AYAM", f"{total_ayam:,}"),
        (c2, "🏡", "TOTAL KANDANG", f"{total_kandang}"),
        (c3, "🥚", "TELUR BAIK", f"{telur_baik:,}"),
        (c4, "💰", "TOTAL PENJUALAN", rupiah(total_penjualan))
    ]

    for col, icon, label, value in metrics:
        with col:
            st.markdown(f"""
            <div class="metric-card">
                <div class="metric-icon">{icon}</div>
                <div class="metric-label">{label}</div>
                <div class="metric-value">{value}</div>
            </div>
            """, unsafe_allow_html=True)

    st.write("")

    c5, c6, c7 = st.columns(3)

    for col, label, value in [
        (c5, "TELUR RUSAK", f"{telur_rusak:,}"),
        (c6, "TOTAL PENGELUARAN", rupiah(total_pengeluaran)),
        (c7, "SELISIH PENJUALAN - PENGELUARAN", rupiah(laba))
    ]:
        with col:
            st.markdown(f"""
            <div class="section-card">
                <div style="color:#94A3B8;font-size:12px;">
                    {label}
                </div>
                <div style="font-size:22px;font-weight:800;
                color:#2DD4BF;margin-top:8px;">
                    {value}
                </div>
            </div>
            """, unsafe_allow_html=True)

    st.divider()

    st.subheader("📈 Grafik Produksi Telur Harian")

    grafik = get_data("""
        SELECT
            tanggal,
            SUM(telur_baik) AS telur_baik,
            SUM(telur_rusak) AS telur_rusak
        FROM produksi_telur
        GROUP BY tanggal
        ORDER BY tanggal
    """)

    if not grafik.empty:
        grafik["tanggal"] = pd.to_datetime(grafik["tanggal"])
        st.line_chart(
            grafik.set_index("tanggal")[
                ["telur_baik", "telur_rusak"]
            ]
        )
    else:
        st.info("Belum ada data produksi telur.")

    st.subheader("🏡 Produksi Berdasarkan Kandang")

    kandang_chart = get_data("""
        SELECT
            k.nama_kandang,
            SUM(p.telur_baik) AS telur_baik
        FROM produksi_telur p
        JOIN kandang k
            ON p.id_kandang = k.id_kandang
        GROUP BY k.nama_kandang
        ORDER BY k.nama_kandang
    """)

    if not kandang_chart.empty:
        st.bar_chart(
            kandang_chart.set_index("nama_kandang")
        )


# ==========================================
# 7. HALAMAN DATA
# ==========================================

elif menu == "🏡 Data Kandang":
    st.subheader("🏡 Data Kandang")
    df = get_data("SELECT * FROM kandang ORDER BY id_kandang")
    st.dataframe(df, use_container_width=True, hide_index=True)

elif menu == "🐔 Data Ayam":
    st.subheader("🐔 Data Ayam")
    df = get_data("""
        SELECT a.*, k.nama_kandang
        FROM ayam a
        LEFT JOIN kandang k ON a.id_kandang=k.id_kandang
        ORDER BY a.id_ayam
    """)
    st.dataframe(df, use_container_width=True, hide_index=True)

elif menu == "🌾 Data Pakan":
    st.subheader("🌾 Data Pakan")
    df = get_data("SELECT * FROM pakan ORDER BY id_pakan")
    st.dataframe(df, use_container_width=True, hide_index=True)

elif menu == "🍽️ Pemberian Pakan":
    st.subheader("🍽️ Riwayat Pemberian Pakan")
    df = get_data("""
        SELECT pp.*, k.nama_kandang, p.nama_pakan
        FROM pemberian_pakan pp
        LEFT JOIN kandang k ON pp.id_kandang=k.id_kandang
        LEFT JOIN pakan p ON pp.id_pakan=p.id_pakan
        ORDER BY pp.tanggal DESC
    """)
    st.dataframe(df, use_container_width=True, hide_index=True)

elif menu == "🥚 Produksi Telur":
    st.subheader("🥚 Data Produksi Telur")
    df = get_data("""
        SELECT p.*, k.nama_kandang
        FROM produksi_telur p
        LEFT JOIN kandang k ON p.id_kandang=k.id_kandang
        ORDER BY p.tanggal DESC
    """)
    st.dataframe(df, use_container_width=True, hide_index=True)

elif menu == "👥 Data Pelanggan":
    st.subheader("👥 Data Pelanggan")
    df = get_data("SELECT * FROM pelanggan ORDER BY id_pelanggan")
    st.dataframe(df, use_container_width=True, hide_index=True)

elif menu == "💰 Penjualan":
    st.subheader("💰 Data Penjualan")
    df = get_data("""
        SELECT p.*, pl.nama_pelanggan
        FROM penjualan p
        LEFT JOIN pelanggan pl
            ON p.id_pelanggan=pl.id_pelanggan
        ORDER BY p.tanggal DESC
    """)
    st.dataframe(df, use_container_width=True, hide_index=True)

elif menu == "📊 Pengeluaran":
    st.subheader("📊 Data Pengeluaran")
    df = get_data("""
        SELECT * FROM pengeluaran
        ORDER BY tanggal DESC
    """)
    st.dataframe(df, use_container_width=True, hide_index=True)


# ==========================================
# 8. HALAMAN LAPORAN
# ==========================================

elif menu == "📥 Laporan":

    st.subheader("📥 Pusat Download Laporan")

    pilihan = {
        "Data Kandang": "SELECT * FROM kandang",
        "Data Ayam": "SELECT * FROM ayam",
        "Data Pakan": "SELECT * FROM pakan",
        "Pemberian Pakan": "SELECT * FROM pemberian_pakan",
        "Produksi Telur": "SELECT * FROM produksi_telur",
        "Data Pelanggan": "SELECT * FROM pelanggan",
        "Penjualan": "SELECT * FROM penjualan",
        "Pengeluaran": "SELECT * FROM pengeluaran"
    }

    nama = st.selectbox(
        "Pilih laporan",
        list(pilihan.keys())
    )

    df_laporan = get_data(pilihan[nama])

    st.write("Jumlah data:", len(df_laporan))
    st.dataframe(
        df_laporan,
        use_container_width=True,
        hide_index=True
    )

    col1, col2 = st.columns(2)

    with col1:
        st.download_button(
            "📄 Download CSV",
            data=df_laporan.to_csv(index=False).encode("utf-8"),
            file_name=f"{nama.lower().replace(' ', '_')}.csv",
            mime="text/csv"
        )

    with col2:
        buffer = io.BytesIO()

        with pd.ExcelWriter(
            buffer,
            engine="openpyxl"
        ) as writer:
            df_laporan.to_excel(
                writer,
                index=False,
                sheet_name="Laporan"
            )

        st.download_button(
            "📊 Download Excel",
            data=buffer.getvalue(),
            file_name=f"{nama.lower().replace(' ', '_')}.xlsx",
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
        )


# ==========================================
# 9. FOOTER
# ==========================================

st.divider()

st.markdown("""
<div style="text-align:center;color:#64748B;
font-size:12px;padding:10px;">
    POULTRY FARM MANAGEMENT SYSTEM
    <br>
    Database: PostgreSQL Neon | November 2026
</div>
""", unsafe_allow_html=True)

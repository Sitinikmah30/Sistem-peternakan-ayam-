import streamlit as st
import pandas as pd
import psycopg
import io

# ==========================================
# 1. KONFIGURASI
# ==========================================

st.set_page_config(
    page_title="Poultry Farm Management",
    page_icon="🐔",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ==========================================
# 2. TEMA PREMIUM NATURAL
# ==========================================

st.markdown("""
<style>
.stApp {
    background: #F6F4EC;
    color: #34483A;
}

[data-testid="stHeader"] {
    background: transparent;
}

[data-testid="stSidebar"] {
    background: #E9EDE3;
    border-right: 1px solid #D9E1D3;
}

[data-testid="stSidebar"] * {
    color: #34483A;
}

.block-container {
    padding-top: 2rem;
    padding-bottom: 2rem;
    max-width: 1500px;
}

h1, h2, h3 {
    color: #344F3B !important;
    font-weight: 750 !important;
}

p, label {
    color: #647568;
}

.metric-card {
    background: #FFFFFF;
    border: 1px solid #E5E9DF;
    border-radius: 18px;
    padding: 22px;
    min-height: 145px;
    box-shadow: 0 3px 12px rgba(52,79,59,0.04);
}

.metric-icon {
    font-size: 25px;
    margin-bottom: 10px;
}

.metric-label {
    color: #829084;
    font-size: 12px;
    font-weight: 700;
    letter-spacing: 1px;
}

.metric-value {
    color: #344F3B;
    font-size: 27px;
    font-weight: 800;
    margin-top: 8px;
    overflow-wrap: anywhere;
}

.section-card {
    background: #FFFFFF;
    border: 1px solid #E5E9DF;
    border-radius: 17px;
    padding: 22px;
    margin-bottom: 15px;
}

.info-card {
    background: #E8EFE4;
    border-radius: 15px;
    padding: 18px;
}

.stButton > button,
.stDownloadButton > button {
    background: #55765B;
    color: white;
    border: none;
    border-radius: 10px;
    font-weight: 650;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #3F6248;
    color: white;
    border: none;
}

div[data-testid="stDataFrame"] {
    background: white;
    border: 1px solid #E5E9DF;
    border-radius: 12px;
    padding: 5px;
}

.stSelectbox > div > div {
    background: white;
    border-radius: 9px;
}

hr {
    border-color: #DDE4D8;
}

[data-testid="stMetric"] {
    background: white;
    padding: 16px;
    border: 1px solid #E5E9DF;
    border-radius: 13px;
}

[data-testid="stMetricValue"] {
    color: #42664A;
}

footer {
    visibility: hidden;
}
</style>
""", unsafe_allow_html=True)


# ==========================================
# 3. KONEKSI DATABASE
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


def rupiah(nilai):
    return "Rp " + f"{nilai:,.0f}".replace(",", ".")


def metric_card(icon, label, value):
    st.markdown(f"""
    <div class="metric-card">
        <div class="metric-icon">{icon}</div>
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
    </div>
    """, unsafe_allow_html=True)


def show_table(df):
    st.dataframe(
        df,
        use_container_width=True,
        hide_index=True
    )


# ==========================================
# 4. SIDEBAR
# ==========================================

with st.sidebar:

    st.markdown("""
    <div style="padding:15px 5px 25px 5px;">
        <div style="font-size:40px;">🐔</div>
        <div style="font-size:21px;font-weight:850;
        color:#344F3B;">
            POULTRY FARM
        </div>
        <div style="font-size:10px;letter-spacing:2px;
        color:#829084;">
            MANAGEMENT SYSTEM
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.divider()

    st.markdown("**MAIN MENU**")

    menu = st.radio(
        "Navigasi",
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
        ],
        label_visibility="collapsed"
    )

    st.divider()

    st.markdown("""
    <div class="info-card">
        <div style="font-size:11px;color:#718273;
        font-weight:700;">DATABASE STATUS</div>
        <div style="font-size:14px;font-weight:750;
        color:#42664A;margin-top:5px;">
            ● PostgreSQL Connected
        </div>
        <div style="font-size:11px;color:#718273;
        margin-top:12px;">DATA PERIOD</div>
        <div style="font-weight:700;color:#344F3B;">
            November 2026
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==========================================
# 5. HEADER
# ==========================================

st.markdown("""
<div style="margin-bottom:25px;">
    <div style="color:#789078;font-size:12px;
    letter-spacing:2px;font-weight:800;">
        FARM MANAGEMENT OVERVIEW
    </div>
    <h1 style="margin:5px 0 3px 0;">
        Poultry Dashboard
    </h1>
    <p style="color:#829084;font-size:14px;">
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

    st.markdown("### Ringkasan Peternakan")
    st.caption("Informasi utama operasional peternakan")

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_card("🐔", "TOTAL POPULASI AYAM",
                    f"{total_ayam:,} ekor")

    with c2:
        metric_card("🏡", "JUMLAH KANDANG",
                    f"{total_kandang} kandang")

    with c3:
        metric_card("🥚", "TELUR BERKUALITAS",
                    f"{telur_baik:,} butir")

    with c4:
        metric_card("💰", "TOTAL PENJUALAN",
                    rupiah(total_penjualan))

    st.write("")

    c5, c6, c7 = st.columns(3)

    with c5:
        metric_card("🥚", "TELUR RUSAK",
                    f"{telur_rusak:,} butir")

    with c6:
        metric_card("📉", "TOTAL PENGELUARAN",
                    rupiah(total_pengeluaran))

    with c7:
        metric_card("📈", "SELISIH KEUANGAN",
                    rupiah(laba))

    st.write("")
    st.divider()

    # GRAFIK PRODUKSI

    st.markdown("### 📈 Analisis Produksi Telur")
    st.caption("Perkembangan produksi telur berdasarkan tanggal")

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
        grafik = grafik.set_index("tanggal")

        st.line_chart(
            grafik[["telur_baik", "telur_rusak"]],
            color=["#55765B", "#D9A078"]
        )
    else:
        st.info("Belum ada data produksi telur.")

    st.write("")

    # PRODUKSI PER KANDANG

    st.markdown("### 🏡 Performa Setiap Kandang")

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
            kandang_chart.set_index("nama_kandang"),
            color="#789078"
        )

    st.write("")
    st.divider()

    # ANALISIS KEUANGAN

    st.markdown("### 💰 Analisis Keuangan")
    st.caption("Perbandingan penjualan dan pengeluaran harian")

    penjualan_harian = get_data("""
        SELECT
            tanggal,
            SUM(total_harga) AS penjualan
        FROM penjualan
        GROUP BY tanggal
        ORDER BY tanggal
    """)

    pengeluaran_harian = get_data("""
        SELECT
            tanggal,
            SUM(jumlah) AS pengeluaran
        FROM pengeluaran
        GROUP BY tanggal
        ORDER BY tanggal
    """)

    if not penjualan_harian.empty or not pengeluaran_harian.empty:

        if not penjualan_harian.empty:
            penjualan_harian["tanggal"] = pd.to_datetime(
                penjualan_harian["tanggal"]
            )
            penjualan_harian = penjualan_harian.set_index("tanggal")

        if not pengeluaran_harian.empty:
            pengeluaran_harian["tanggal"] = pd.to_datetime(
                pengeluaran_harian["tanggal"]
            )
            pengeluaran_harian = pengeluaran_harian.set_index("tanggal")

        keuangan = pd.concat(
            [
                penjualan_harian,
                pengeluaran_harian
            ],
            axis=1
        ).fillna(0)

        st.bar_chart(
            keuangan,
            color=["#55765B", "#D9A078"]
        )

    # RINGKASAN PRODUKTIVITAS

    st.write("")
    st.divider()

    st.markdown("### 🥚 Indikator Produktivitas")

    if total_ayam > 0 and not grafik.empty:
        jumlah_hari = grafik.index.nunique()

        if jumlah_hari > 0:
            produktivitas = (
                telur_baik / (total_ayam * jumlah_hari)
            ) * 100

            produktivitas = min(produktivitas, 100)

            st.metric(
                "Rata-rata produksi telur per ayam per hari",
                f"{produktivitas:.2f}%"
            )

            st.progress(
                int(produktivitas)
            )

            st.caption(
                "Perhitungan menggunakan total telur baik dibagi "
                "populasi ayam dikali jumlah hari produksi tercatat."
            )

    st.success(
        "Dashboard berhasil menampilkan ringkasan data peternakan."
    )


# ==========================================
# 7. HALAMAN DATA
# ==========================================

elif menu == "🏡 Data Kandang":

    st.subheader("🏡 Data Kandang")
    df = get_data(
        "SELECT * FROM kandang ORDER BY id_kandang"
    )
    show_table(df)


elif menu == "🐔 Data Ayam":

    st.subheader("🐔 Data Populasi Ayam")

    df = get_data("""
        SELECT a.*, k.nama_kandang
        FROM ayam a
        LEFT JOIN kandang k
            ON a.id_kandang=k.id_kandang
        ORDER BY a.id_ayam
    """)

    show_table(df)


elif menu == "🌾 Data Pakan":

    st.subheader("🌾 Manajemen Data Pakan")

    df = get_data(
        "SELECT * FROM pakan ORDER BY id_pakan"
    )

    show_table(df)


elif menu == "🍽️ Pemberian Pakan":

    st.subheader("🍽️ Riwayat Pemberian Pakan")

    df = get_data("""
        SELECT pp.*, k.nama_kandang, p.nama_pakan
        FROM pemberian_pakan pp
        LEFT JOIN kandang k
            ON pp.id_kandang=k.id_kandang
        LEFT JOIN pakan p
            ON pp.id_pakan=p.id_pakan
        ORDER BY pp.tanggal DESC
    """)

    show_table(df)


elif menu == "🥚 Produksi Telur":

    st.subheader("🥚 Data Produksi Telur")

    df = get_data("""
        SELECT p.*, k.nama_kandang
        FROM produksi_telur p
        LEFT JOIN kandang k
            ON p.id_kandang=k.id_kandang
        ORDER BY p.tanggal DESC
    """)

    show_table(df)


elif menu == "👥 Data Pelanggan":

    st.subheader("👥 Data Pelanggan")

    df = get_data(
        "SELECT * FROM pelanggan ORDER BY id_pelanggan"
    )

    show_table(df)


elif menu == "💰 Penjualan":

    st.subheader("💰 Data Penjualan")

    df = get_data("""
        SELECT p.*, pl.nama_pelanggan
        FROM penjualan p
        LEFT JOIN pelanggan pl
            ON p.id_pelanggan=pl.id_pelanggan
        ORDER BY p.tanggal DESC
    """)

    show_table(df)


elif menu == "📊 Pengeluaran":

    st.subheader("📊 Data Pengeluaran")

    df = get_data("""
        SELECT * FROM pengeluaran
        ORDER BY tanggal DESC
    """)

    show_table(df)


# ==========================================
# 8. LAPORAN
# ==========================================

elif menu == "📥 Laporan":

    st.subheader("📥 Pusat Laporan Peternakan")

    st.caption(
        "Pilih kategori data untuk melihat dan mengunduh laporan."
    )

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
        "Pilih kategori laporan",
        list(pilihan.keys())
    )

    df_laporan = get_data(pilihan[nama])

    st.metric(
        "Jumlah Data",
        f"{len(df_laporan):,} baris"
    )

    show_table(df_laporan)

    col1, col2 = st.columns(2)

    with col1:

        st.download_button(
            "📄 Download CSV",
            data=df_laporan.to_csv(
                index=False
            ).encode("utf-8"),
            file_name=f"{nama.lower().replace(' ', '_')}.csv",
            mime="text/csv",
            use_container_width=True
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
            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
            use_container_width=True
        )


# ==========================================
# 9. FOOTER
# ==========================================

st.divider()

st.markdown("""
<div style="text-align:center;padding:18px;
color:#829084;font-size:12px;">
    <b style="color:#55765B;">
        POULTRY FARM MANAGEMENT SYSTEM
    </b>
    <br>
    Sistem Informasi Manajemen Peternakan Ayam Petelur
    <br><br>
    PostgreSQL Neon | Data Periode November 2026
</div>
""", unsafe_allow_html=True)

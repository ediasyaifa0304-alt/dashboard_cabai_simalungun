import textwrap
import streamlit as st
import pandas as pd
import psycopg2
import plotly.express as px
import io
import html
from datetime import datetime

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import cm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)

st.set_page_config(
    page_title="Dashboard Cabai Simalungun",
    page_icon="🌶️",
    layout="wide"
)
st.markdown(r"""<style>
:root {color-scheme:light; --ink:#18372f; --muted:#60736b; --paper:#f4f6f1; --green:#216653; --red:#bd473e; --gold:#c49b55; --border:#e1e7df;}
.stApp, [data-testid="stAppViewContainer"] {background:#f4f6f1 !important; color:#18372f !important;}
[data-testid="stHeader"] {background:rgba(244,246,241,.95) !important;}
[data-testid="stHeader"] button {color:#18372f !important;}
.block-container {max-width:1450px; padding:2.1rem 2.6rem 3rem;}
[data-testid="stMainBlockContainer"], [data-testid="stSidebar"] {font-family:Inter, system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;}
[data-testid="stMainBlockContainer"] h1,[data-testid="stMainBlockContainer"] h2,[data-testid="stMainBlockContainer"] h3 {color:#18372f; font-weight:750; letter-spacing:-.035em; line-height:1.25;}
[data-testid="stMainBlockContainer"] h2 {font-size:clamp(1.25rem,2vw,1.65rem); padding-top:.3rem;}
[data-testid="stMainBlockContainer"] h3 {font-size:1.13rem;}
[data-testid="stMainBlockContainer"] p {color:#354c43; line-height:1.65;}
[data-testid="stCaptionContainer"] p {font-size:.82rem; color:#60736b !important;}
[data-testid="stMainBlockContainer"] a {color:#216653;}
hr {border-color:#e0e7dd !important; margin:1.1rem 0 !important;}
/* Sidebar */
section[data-testid="stSidebar"] {background:linear-gradient(175deg,#102e28 0%,#193e33 75%,#225044) !important; border-right:1px solid #244b40;}
section[data-testid="stSidebar"] > div {background:transparent !important;}
section[data-testid="stSidebar"] h1,section[data-testid="stSidebar"] h2,section[data-testid="stSidebar"] h3,section[data-testid="stSidebar"] p,section[data-testid="stSidebar"] label {color:#f4f7ef !important;}
section[data-testid="stSidebar"] [data-testid="stCaptionContainer"] p {color:#c1d5ca !important;}
section[data-testid="stSidebar"] hr {border-color:#ffffff22 !important;}
.brand-name {font-size:17px;font-weight:750;letter-spacing:-.4px;color:#fff;line-height:1.25;}
.brand-note {font-size:11px;color:#b7cec0;line-height:1.5;margin-top:5px;}
.nav-heading {font-size:10px;font-weight:750;letter-spacing:1.6px;color:#abc6b6;margin:10px 0 6px;}
.side-nav {display:flex;flex-direction:column;gap:4px;}
.side-nav a {display:flex;align-items:center;gap:10px;color:#e9f3ed !important;text-decoration:none !important;font-size:12.5px;font-weight:550;padding:10px 11px;border-radius:9px;border:1px solid transparent;transition:background .2s,transform .2s;}
.side-nav a:hover,.side-nav a:focus-visible {background:#ffffff14;border-color:#ffffff24;transform:translateX(3px);}
.side-nav .nav-no {color:#e4bd79;font-size:10px;font-weight:750;min-width:20px;}
section[data-testid="stSidebar"] [data-baseweb="select"] > div {background:#fcfdf9 !important;border:1px solid #cddbd1 !important;border-radius:9px;color:#17372e !important;}
section[data-testid="stSidebar"] [data-baseweb="select"] input {color:#17372e !important;}
section[data-testid="stSidebar"] [data-baseweb="select"] svg {color:#38624f !important;}
section[data-testid="stSidebar"] [data-baseweb="tag"] {background:#e2eee5 !important;border-radius:6px;}
section[data-testid="stSidebar"] [data-baseweb="tag"] span {color:#214c3c !important;}
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {font-size:13px;font-weight:650;}
/* Cards, tables, charts */
.kpi-grid {display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:16px;margin:4px 0 12px;}
.kpi-card {background:#fff;position:relative;overflow:hidden;border:1px solid #dfe7df;border-radius:17px;padding:20px 19px 18px;box-shadow:0 5px 20px #15392a08;min-height:166px;animation:rise .55s ease both;transition:transform .22s,box-shadow .22s;}
.kpi-card:nth-child(2){animation-delay:.09s}.kpi-card:nth-child(3){animation-delay:.18s}
.kpi-card:hover {transform:translateY(-4px);box-shadow:0 12px 28px #15392a13;}
.kpi-top {display:flex;align-items:center;justify-content:space-between;gap:8px;}
.kpi-label {font-size:11px;font-weight:750;letter-spacing:.7px;text-transform:uppercase;color:#556b60;}
.kpi-symbol {width:37px;height:37px;display:grid;place-items:center;flex:none;border-radius:11px;font-size:20px;font-weight:600;background:#e6f1e8;color:#216653;}
.kpi-card.red .kpi-symbol {background:#faeae6;color:#b8433a;}.kpi-card.gold .kpi-symbol {background:#f7efde;color:#936b26;}
.kpi-value {font-size:clamp(1.5rem,2.7vw,2.35rem);font-weight:780;letter-spacing:-1.2px;color:#18372f;font-variant-numeric:tabular-nums;line-height:1.25;margin:16px 0 7px;overflow-wrap:anywhere;}
.kpi-unit {font-size:12px;letter-spacing:0;font-weight:600;color:#60736b;white-space:nowrap;}
.kpi-note {font-size:12px;color:#60736b;line-height:1.5;}
.filter-summary {font-size:12px;color:#4a6255;padding:10px 14px;background:#e9efe6;border-radius:9px;margin:0 0 10px;border:1px solid #dde7da;}
[data-testid="stMetric"] {background:#fff !important;border:1px solid #e0e7df !important;border-radius:13px !important;padding:17px 16px !important;min-height:105px;box-shadow:0 4px 14px #15392a07;transition:transform .2s,box-shadow .2s;}
[data-testid="stMetric"]:hover {transform:translateY(-2px);box-shadow:0 9px 20px #15392a12;}
[data-testid="stMetricLabel"] p {font-size:12px !important;color:#546b60 !important;font-weight:650;}
[data-testid="stMetricValue"], [data-testid="stMetricValue"] > div {color:#18372f !important;font-size:clamp(1.15rem,2.1vw,1.7rem) !important;font-weight:750 !important;letter-spacing:-.5px;}
[data-testid="stPlotlyChart"] {background:#fff !important;border:1px solid #e0e7df;border-radius:16px;padding:10px;box-shadow:0 4px 18px #15392a07;transition:box-shadow .2s;overflow:hidden;}
[data-testid="stPlotlyChart"]:hover {box-shadow:0 8px 22px #15392a12;}
[data-testid="stDataFrame"],[data-testid="stExpander"] {background:#fff !important;border:1px solid #e0e7df;border-radius:12px;overflow:hidden;}
[data-testid="stVerticalBlockBorderWrapper"] {border-color:#e0e7df !important;border-radius:14px !important;}
.stButton > button,.stDownloadButton > button {background:#216653 !important;color:#fff !important;border:1px solid #216653 !important;border-radius:10px;min-height:43px;transition:background .18s,transform .18s;}
.stButton > button p,.stDownloadButton > button p {color:#fff !important;font-weight:650;}
.stButton > button:hover,.stDownloadButton > button:hover {background:#174d3e !important;transform:translateY(-1px);}
section[data-testid="stSidebar"] .stButton > button {background:#e5efe6 !important;border-color:#e5efe6 !important;color:#17372e !important;}
section[data-testid="stSidebar"] .stButton > button p {color:#17372e !important;}
.stTabs [data-baseweb="tab"] {color:#35574a;font-weight:650;}
.stTabs [aria-selected="true"] {color:#216653 !important;}
@keyframes rise {from {opacity:0;transform:translateY(10px)}to {opacity:1;transform:translateY(0)}}
@media(max-width:900px){.block-container {padding:1.5rem 1rem 2rem;}.kpi-grid{gap:10px;}.kpi-card{padding:15px;}}
@media(max-width:650px){.kpi-grid{grid-template-columns:1fr;}.kpi-card{min-height:0;}.kpi-value{margin:8px 0 5px;}.kpi-symbol{width:32px;height:32px;}.block-container{padding-top:1rem;}}
@media(prefers-reduced-motion:reduce){.kpi-card,.side-nav a,[data-testid="stMetric"],.stButton > button,.stDownloadButton > button{animation:none !important;transition:none !important;}}
</style>""", unsafe_allow_html=True)

# Identitas dan navigasi; logo asli tetap digunakan jika tersedia.
from pathlib import Path
logo_col, brand_col = st.sidebar.columns([1, 3], gap="small")
with logo_col:
    if Path("logo_simalungun.png").is_file():
        st.image("logo_simalungun.png", width=60)
with brand_col:
    st.markdown('<div class="brand-name">Simalungun<br>Data Pertanian</div><div class="brand-note">Dashboard produksi hortikultura</div>', unsafe_allow_html=True)
st.sidebar.divider()
nav_items = [
    ("ringkasan-dashboard", "Ringkasan dashboard"),
    ("grafik-bulanan", "Tren produksi bulanan"),
    ("perbandingan-tahunan", "Perbandingan tahunan"),
    ("produksi-komoditas", "Produksi per komoditas"),
    ("luas-panen", "Perkembangan luas panen"),
    ("data-bulanan", "Data produksi bulanan"),
    ("analisis-otomatis", "Ringkasan analisis"),
    ("analisis-tren-komoditas", "Tren komoditas"),
    ("kontribusi-komoditas", "Kontribusi komoditas"),
    ("produktivitas-lahan", "Produktivitas dan efisiensi"),
    ("unduh-laporan", "Unduh laporan"),
]
st.sidebar.markdown('<div class="nav-heading">NAVIGASI</div><nav class="side-nav">' + ''.join(f'<a href="#{target}"><span class="nav-no">{i:02d}</span>{label}</a>' for i,(target,label) in enumerate(nav_items,1)) + '</nav>', unsafe_allow_html=True)
st.sidebar.divider()

# Hero dalam iframe: SVG dan animasi CSS mandiri, tanpa aset eksternal.
st.components.v1.html(r"""
<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><style>
*{box-sizing:border-box}body{margin:0;font-family:Inter,system-ui,-apple-system,BlinkMacSystemFont,"Segoe UI",sans-serif;color:#fff;}
.hero{height:282px;position:relative;isolation:isolate;overflow:hidden;background:radial-gradient(ellipse at 88% 20%,#417b62 0%,transparent 55%),linear-gradient(115deg,#102f29,#215343 66%,#2b624e);border-radius:22px;padding:30px 34px;display:flex;align-items:center;justify-content:space-between;gap:16px;}
.hero:before{content:"";position:absolute;inset:0;z-index:-1;opacity:.22;background-image:radial-gradient(#d7efcc 1px,transparent 1px);background-size:22px 22px;mask-image:linear-gradient(90deg,transparent 55%,#000);}
.copy{flex:1;min-width:0;animation:appear .65s ease both;z-index:2;}
.eyebrow{font-size:10px;letter-spacing:1.8px;font-weight:750;color:#d4e7c8;display:flex;align-items:center;gap:9px;}.eyebrow:before{content:"";width:7px;height:7px;background:#e4bb78;border-radius:50%;}
h1{font-size:clamp(27px,4vw,43px);line-height:1.1;letter-spacing:-1.7px;font-weight:770;margin:13px 0 6px;}
h2{font-size:clamp(15px,2vw,21px);font-weight:500;color:#e3eddc;margin:0;}
p{font-size:13px;color:#d1e2d7;max-width:520px;line-height:1.55;margin:13px 0 17px;}
.period{display:inline-flex;gap:9px;align-items:center;padding:8px 11px;font-size:10px;letter-spacing:.6px;background:#ffffff10;border:1px solid #ffffff25;border-radius:7px;color:#e0ebdd;}.period b{color:#fff;letter-spacing:0;font-size:12px;}
.art{width:36%;max-width:320px;height:235px;flex:none;position:relative;display:grid;place-items:center;}
.orbit{width:225px;height:225px;border:1px solid #e1efd52b;border-radius:50%;position:absolute;}.orbit.two{width:285px;height:285px;border-style:dashed;animation:spin 38s linear infinite;}
.glass{width:185px;height:185px;display:grid;place-items:center;background:linear-gradient(145deg,#ffffff20,#ffffff05);border:1px solid #ffffff35;border-radius:36px;box-shadow:0 16px 35px #09261e55;transform:rotate(-8deg);}
.pepper{width:180px;height:180px;filter:drop-shadow(0 12px 8px #10291c77);animation:float 5s ease-in-out infinite;}
.spark{position:absolute;width:6px;height:6px;border-radius:50%;background:#e8c283;box-shadow:0 0 12px #e8c283;animation:pulse 3.4s ease-in-out infinite;}.s1{top:18px;right:18%;}.s2{bottom:28px;left:10%;animation-delay:1.2s;}
.art-label{position:absolute;bottom:0;font-size:9px;letter-spacing:1.6px;color:#d1e2d2;}
@keyframes appear{from{opacity:0;transform:translateY(10px)}to{opacity:1;transform:translateY(0)}}@keyframes spin{to{transform:rotate(360deg)}}@keyframes float{0%,100%{transform:translateY(0) rotate(6deg)}50%{transform:translateY(-9px) rotate(11deg)}}@keyframes pulse{50%{opacity:.35;transform:scale(.7)}}
@media(max-width:700px){.hero{padding:23px;}.art{width:30%;}.glass{width:132px;height:132px;border-radius:25px;}.pepper{width:125px;height:125px;}.orbit{width:160px;height:160px;}.orbit.two{width:200px;height:200px;}.art-label{display:none;}}
@media(max-width:480px){.hero{padding:18px;gap:0;align-items:flex-start;}.copy{padding-top:7px;}h1{font-size:29px;max-width:95%;}h2{font-size:16px;}p{font-size:12px;max-width:85%;}.eyebrow{font-size:8px;letter-spacing:.8px;}.art{position:absolute;right:-35px;bottom:-32px;width:140px;height:145px;opacity:.65;z-index:-1;}.glass{width:105px;height:105px;}.pepper{width:102px;height:102px;}.orbit{width:130px;height:130px;}.orbit.two{width:175px;height:175px;}}
@media(prefers-reduced-motion:reduce){*{animation:none !important;}}
</style></head><body><section class="hero"><div class="copy"><div class="eyebrow">PUSAT INFORMASI PERTANIAN</div><h1>Dashboard<br>Produksi Cabai</h1><h2>Kabupaten Simalungun</h2><p>Informasi produksi, luas panen, dan produktivitas cabai untuk mendukung analisis pertanian daerah.</p><div class="period">PERIODE DATA <b>2021–2025</b></div></div>
<div class="art" aria-hidden="true"><div class="orbit"></div><div class="orbit two"></div><div class="glass"><svg class="pepper" viewBox="0 0 220 220" xmlns="http://www.w3.org/2000/svg"><defs><linearGradient id="red" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#ff9977"/><stop offset=".37" stop-color="#e84e42"/><stop offset="1" stop-color="#9c252e"/></linearGradient><linearGradient id="green"><stop stop-color="#c3df8d"/><stop offset="1" stop-color="#4a804c"/></linearGradient></defs><path d="M145 55 C177 61 183 90 164 126 C143 169 91 193 38 179 C27 176 28 171 42 168 C90 156 108 124 111 91 C113 68 126 55 145 55Z" fill="url(#red)" stroke="#ffb392" stroke-opacity=".4" stroke-width="1.5"/><path d="M126 74 C120 119 101 151 62 168" fill="none" stroke="#ffbda2" stroke-width="6" stroke-linecap="round" opacity=".5"/><path d="M119 67 C113 51 129 43 144 47 C151 39 168 45 171 56 C180 62 176 76 164 76 C151 69 141 83 130 73Z" fill="url(#green)"/><path d="M145 51 C144 37 151 24 164 20" fill="none" stroke="#b2d082" stroke-width="10" stroke-linecap="round"/></svg></div><span class="spark s1"></span><span class="spark s2"></span><div class="art-label">HORTIKULTURA · SIMALUNGUN</div></div></section></body></html>
""", height=290, scrolling=False)

# KONEKSI DATABASE NEON
@st.cache_data(ttl=300)
def ambil_data():

    conn = psycopg2.connect(
        st.secrets["DATABASE_URL"]
    )

    try:
        df = pd.read_sql_query("""
    SELECT *
    FROM dw.vw_produksi_bulanan
    ORDER BY tahun, bulan, komoditas
""", conn)

        return df

    finally:
        conn.close()


# MEMUAT DATA
try:
    df = ambil_data()

except Exception as e:
    st.error("Gagal menghubungkan database Neon.")
    st.error(str(e))
    st.stop()
# =========================================
# FILTER DATA
# =========================================

st.sidebar.markdown('<div class="nav-heading">FILTER DATA</div>', unsafe_allow_html=True)

st.sidebar.caption(
    "Atur periode dan komoditas untuk menyesuaikan analisis."
)

tahun = st.sidebar.multiselect(
    "Pilih Tahun",
    sorted(df["tahun"].unique()),
    default=sorted(df["tahun"].unique())
)

komoditas = st.sidebar.multiselect(
    "Pilih Komoditas",
    sorted(df["komoditas"].unique()),
    default=sorted(df["komoditas"].unique())
)

data = df[
    (df["tahun"].isin(tahun)) &
    (df["komoditas"].isin(komoditas))
].copy()

if data.empty:
    st.warning("Tidak ada data untuk pilihan tersebut.")
    st.stop()


# RINGKASAN DATA
total_produksi = data["produksi_ton"].sum()
total_luas = data["luas_panen_ha"].sum()

produktivitas = (
    total_produksi / total_luas
    if total_luas > 0 else 0
)

# =========================================
# RINGKASAN DATA - PREMIUM KPI DASHBOARD
# =========================================

st.divider()

st.markdown('<div id="ringkasan-dashboard"></div>', unsafe_allow_html=True)
st.header("Ringkasan Data")

st.caption(
    "Indikator utama produksi cabai berdasarkan "
    "periode dan komoditas yang dipilih."
)

# KPI visual: nilai mengikuti filter; format angka Indonesia.
def format_id(value, decimals=0):
    return f"{value:,.{decimals}f}".replace(",", "_").replace(".", ",").replace("_", ".")

st.markdown(
    f'<div class="filter-summary">Periode terpilih: <b>{html.escape(", ".join(map(str, tahun)))}</b> &nbsp; · &nbsp; {len(komoditas)} komoditas</div>',
    unsafe_allow_html=True,
)
st.markdown(f"""<div class="kpi-grid">
<div class="kpi-card red"><div class="kpi-top"><span class="kpi-label">Total produksi</span><span class="kpi-symbol" aria-hidden="true">↗</span></div><div class="kpi-value">{format_id(total_produksi)} <span class="kpi-unit">ton</span></div><div class="kpi-note">Akumulasi produksi komoditas terpilih.</div></div>
<div class="kpi-card"><div class="kpi-top"><span class="kpi-label">Luas panen</span><span class="kpi-symbol" aria-hidden="true">▧</span></div><div class="kpi-value">{format_id(total_luas)} <span class="kpi-unit">ha</span></div><div class="kpi-note">Akumulasi luas panen periode terpilih.</div></div>
<div class="kpi-card gold"><div class="kpi-top"><span class="kpi-label">Produktivitas tertimbang</span><span class="kpi-symbol" aria-hidden="true">≈</span></div><div class="kpi-value">{format_id(produktivitas, 2)} <span class="kpi-unit">ton/ha</span></div><div class="kpi-note">Total produksi dibagi total luas panen.</div></div>
</div>""", unsafe_allow_html=True)

st.divider()

# NAMA BULAN
bulan_nama = {
    1: "Januari", 2: "Februari",
    3: "Maret", 4: "April",
    5: "Mei", 6: "Juni",
    7: "Juli", 8: "Agustus",
    9: "September", 10: "Oktober",
    11: "November", 12: "Desember"
}

urutan_bulan = list(bulan_nama.values())

data["nama_bulan"] = data["bulan"].map(bulan_nama)
st.markdown(
    '<div id="grafik-bulanan"></div>',
    unsafe_allow_html=True
)
# GRAFIK PRODUKSI BULANAN
st.divider()
st.header("Grafik Produksi Cabai Bulanan")

produksi = (
    data.groupby(
        ["tahun", "bulan"],
        as_index=False
    )["produksi_ton"].sum()
)

produksi["nama_bulan"] = produksi["bulan"].map(bulan_nama)

# =========================================
# GRAFIK PRODUKSI BULANAN - PREMIUM
# =========================================

fig1 = px.line(
    produksi.assign(tahun=produksi["tahun"].astype(str)),
    x="nama_bulan",
    y="produksi_ton",
    color="tahun",
    markers=True,

    category_orders={
        "nama_bulan": urutan_bulan
    },

    color_discrete_map={"2021": "#216653", "2022": "#bd473e", "2023": "#aa7b2b", "2024": "#4a7895", "2025": "#81719b"},

    labels={
        "nama_bulan": "Bulan",
        "produksi_ton": "Produksi (Ton)",
        "tahun": "Tahun"
    }
)

# PENGATURAN GARIS DAN TITIK DATA
fig1.update_traces(
    line=dict(width=3),

    marker=dict(
        size=8,
        line=dict(
            width=1.5,
            color="#FFFFFF"
        )
    ),

    hovertemplate=(
        "Produksi: %{y:,.2f} Ton"
        "<extra></extra>"
    )
)

# PENGATURAN TAMPILAN GRAFIK
fig1.update_layout(

    template="plotly_white",

    height=480,

    autosize=True,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="#FFFFFF",

    font=dict(
        family="Inter, Segoe UI, Arial, sans-serif",
        size=12,
        color="#365348"
    ),

    hovermode="x unified",

    margin=dict(
        l=35,
        r=25,
        t=65,
        b=45
    ),

    legend=dict(
        title="Tahun Produksi",
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    ),

    xaxis=dict(
        title="Bulan",
        categoryorder="array",
        categoryarray=urutan_bulan,
        showgrid=False,
        linecolor="#dce6dd"
    ),

    yaxis=dict(
        title="Produksi (Ton)",
        rangemode="tozero",
        gridcolor="#e9eee8",
        zeroline=False,
        tickformat=",.0f"
    )
)

# TAMPILKAN GRAFIK
st.plotly_chart(
    fig1,
    use_container_width=True,
    config={
        
        "displaylogo": False,
        "responsive": True
    }
)

# GRAFIK PRODUKSI TAHUNAN
st.markdown('<div id="perbandingan-tahunan"></div>', unsafe_allow_html=True)
st.header("Perbandingan Produksi Tahunan")

tahunan = (
    data.groupby("tahun", as_index=False)
    ["produksi_ton"].sum()
)
tahunan["tahun_label"] = (
    tahunan["tahun"].astype(int).astype(str)
)

# =========================================
# PERBANDINGAN PRODUKSI TAHUNAN - PREMIUM
# =========================================

fig2 = px.bar(
    tahunan,

    x="tahun_label",
    y="produksi_ton",

    color="tahun_label",

    text="produksi_ton",

    color_discrete_map={
        "2021": "#216653",
        "2022": "#bd473e",
        "2023": "#aa7b2b",
        "2024": "#4a7895",
        "2025": "#81719b"
    },

    labels={
        "tahun_label": "Tahun",
        "produksi_ton": "Produksi (Ton)"
    }
)

# LABEL ANGKA DI ATAS BATANG
fig2.update_traces(

    texttemplate="%{y:,.0f}",

    textposition="outside",

    cliponaxis=False,

    marker_line_color="#FFFFFF",

    marker_line_width=1.5,

    hovertemplate=(
        "Tahun: %{x}<br>"
        "Produksi: %{y:,.2f} Ton"
        "<extra></extra>"
    )
)

# TAMPILAN GRAFIK
fig2.update_layout(

    template="plotly_white",

    height=450,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="#FFFFFF",

    font=dict(
        family="Inter, Segoe UI, Arial, sans-serif",
        size=12,
        color="#365348"
    ),

    showlegend=False,

    margin=dict(
        l=35,
        r=30,
        t=65,
        b=50
    ),

    bargap=0.42,

    xaxis=dict(
        title="Tahun Produksi",
        type="category",
        showgrid=False,
        linecolor="#dce6dd"
    ),

    yaxis=dict(
        title="Produksi (Ton)",
        rangemode="tozero",
        gridcolor="#e9eee8",
        zeroline=False,
        tickformat=",.0f"
    )
)

# TAMPILKAN GRAFIK
st.plotly_chart(
    fig2,
    use_container_width=True,
    config={
        
        "displaylogo": False,
        "responsive": True
    }
)

st.markdown(
    '<div id="produksi-komoditas"></div>',
    unsafe_allow_html=True
)
# GRAFIK KOMODITAS
st.header("Produksi Berdasarkan Komoditas")

komoditas_data = (
    data.groupby(
        ["tahun", "komoditas"],
        as_index=False
    )["produksi_ton"].sum()
)


# =========================================
# PRODUKSI BERDASARKAN KOMODITAS - PREMIUM
# =========================================

fig3 = px.bar(
    komoditas_data,

    x="tahun",
    y="produksi_ton",

    color="komoditas",

    barmode="group",

    category_orders={
        "komoditas": [
            "Cabai Besar",
            "Cabai Keriting",
            "Cabai Rawit"
        ]
    },

    color_discrete_map={
        "Cabai Besar": "#bd473e",
        "Cabai Keriting": "#aa7b2b",
        "Cabai Rawit": "#216653"
    },

    labels={
        "tahun": "Tahun Produksi",
        "produksi_ton": "Produksi (Ton)",
        "komoditas": "Jenis Cabai"
    }
)

# PENGATURAN BATANG DAN TOOLTIP
fig3.update_traces(

    marker_line_color="#FFFFFF",

    marker_line_width=1.2,

    hovertemplate=(
        "Tahun: %{x}<br>"
        "Produksi: %{y:,.2f} Ton"
        "<extra>%{fullData.name}</extra>"
    )
)

# PENGATURAN LAYOUT
fig3.update_layout(

    template="plotly_white",

    height=480,

    autosize=True,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="#FFFFFF",

    font=dict(
        family="Inter, Segoe UI, Arial, sans-serif",
        size=12,
        color="#365348"
    ),

    hovermode="closest",

    bargap=0.22,

    bargroupgap=0.08,

    margin=dict(
        l=40,
        r=30,
        t=80,
        b=50
    ),

    legend=dict(
        title="Jenis Komoditas",
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    ),

    xaxis=dict(
        title="Tahun Produksi",
        type="category",
        showgrid=False,
        linecolor="#dce6dd"
    ),

    yaxis=dict(
        title="Produksi (Ton)",
        rangemode="tozero",
        gridcolor="#e9eee8",
        zeroline=False,
        tickformat=",.0f"
    )
)

# TAMPILKAN GRAFIK
st.plotly_chart(
    fig3,
    use_container_width=True,
    config={
        
        "displaylogo": False,
        "responsive": True
    }
)

st.markdown(
    '<div id="luas-panen"></div>',
    unsafe_allow_html=True
)
# GRAFIK LUAS PANEN
st.header("Perkembangan Luas Panen")

luas = (
    data.groupby(
        ["tahun", "bulan"],
        as_index=False
    )["luas_panen_ha"].sum()
)

luas["nama_bulan"] = luas["bulan"].map(bulan_nama)


# =========================================
# GRAFIK LUAS PANEN - PREMIUM DESIGN
# =========================================

fig4 = px.line(
    luas.assign(tahun=luas["tahun"].astype(str)),

    x="nama_bulan",
    y="luas_panen_ha",

    color="tahun",

    markers=True,

    category_orders={
        "nama_bulan": urutan_bulan
    },

    color_discrete_map={"2021": "#216653", "2022": "#bd473e", "2023": "#aa7b2b", "2024": "#4a7895", "2025": "#81719b"},

    labels={
        "nama_bulan": "Bulan",
        "luas_panen_ha": "Luas Panen (Ha)",
        "tahun": "Tahun"
    }
)

# PENGATURAN GARIS DAN TITIK
fig4.update_traces(

    line=dict(
        width=3
    ),

    marker=dict(
        size=8,
        line=dict(
            width=1.5,
            color="#FFFFFF"
        )
    ),

    hovertemplate=(
        "Luas Panen: %{y:,.2f} Ha"
        "<extra></extra>"
    )
)

# PENGATURAN TAMPILAN
fig4.update_layout(

    template="plotly_white",

    height=460,

    autosize=True,

    paper_bgcolor="rgba(0,0,0,0)",

    plot_bgcolor="#FFFFFF",

    font=dict(
        family="Inter, Segoe UI, Arial, sans-serif",
        size=12,
        color="#365348"
    ),

    hovermode="x unified",

    margin=dict(
        l=45,
        r=25,
        t=65,
        b=45
    ),

    legend=dict(
        title="Tahun",
        orientation="h",
        yanchor="bottom",
        y=1.02,
        xanchor="right",
        x=1
    ),

    xaxis=dict(
        title="Bulan",
        categoryorder="array",
        categoryarray=urutan_bulan,
        showgrid=False,
        linecolor="#dce6dd"
    ),

    yaxis=dict(
        title="Luas Panen (Ha)",
        rangemode="tozero",
        gridcolor="#e9eee8",
        zeroline=False,
        tickformat=",.0f"
    )
)

# TAMPILKAN GRAFIK
st.plotly_chart(
    fig4,
    use_container_width=True,
    config={
        
        "displaylogo": False,
        "responsive": True
    }
)

st.markdown(
    '<div id="data-bulanan"></div>',
    unsafe_allow_html=True
)
# TABEL DATA
st.divider()
st.header("Tabel Data Produksi Cabai")

kolom = [
    "tahun",
    "bulan",
    "kabupaten",
    "komoditas",
    "luas_panen_ha",
    "produksi_ton",
    "produktivitas_ton_ha"
]

# =========================================
# TABEL DATA PRODUKSI CABAI - PREMIUM
# =========================================

st.dataframe(
    data[kolom],

    use_container_width=True,

    hide_index=True,

    height=520,

    column_config={

        "tahun": st.column_config.NumberColumn(
            "Tahun",
            format="%.0f"
        ),

        "bulan": st.column_config.TextColumn(
            "Bulan"
        ),

        "kabupaten": st.column_config.TextColumn(
            "Kabupaten"
        ),

        "komoditas": st.column_config.TextColumn(
            "Jenis Komoditas"
        ),

        "luas_panen_ha": st.column_config.NumberColumn(
            "Luas Panen (Ha)",
            format="%.2f"
        ),

        "produksi_ton": st.column_config.NumberColumn(
            "Produksi (Ton)",
            format="%.2f"
        ),

        "produktivitas_ton_ha": st.column_config.NumberColumn(
            "Produktivitas (Ton/Ha)",
            format="%.2f"
        )
    }
)

# DOWNLOAD DATA
st.download_button(
    "Unduh data CSV",
    data=data[kolom].to_csv(
        index=False
    ).encode("utf-8-sig"),
    file_name="data_cabai_simalungun.csv",
    mime="text/csv"
)

st.divider()
st.caption(
    "Sumber data: Badan Pusat Statistik (BPS) Kabupaten Simalungun "
    "dan data SPH-SBS. "
    "Data mencakup periode 2021–2025, terdiri atas data bulanan "
    "dan tahunan yang telah melalui proses pengolahan dan penyesuaian. "
    "Data tahunan digunakan sebagai pembanding dan rekapitulasi, "
    "sedangkan data bulanan digunakan untuk analisis perkembangan "
    "produksi, luas panen, dan produktivitas. "
    "Data yang merupakan hasil estimasi atau pengolahan dari data "
    "tahunan tidak dikategorikan sebagai observasi bulanan resmi. "
    "Database Neon PostgreSQL digunakan sebagai media penyimpanan data."
)
with st.expander("Sumber Data dan Metodologi Pengolahan"):
    st.markdown("""
    **Sumber Data**
    - Badan Pusat Statistik (BPS) Kabupaten Simalungun.
    - Publikasi Statistik Pertanian Tanaman Hortikultura Sayuran.
    - Data bulanan SPH-SBS.

    **Metodologi Pengolahan**
    1. Pengumpulan data produksi cabai periode 2021–2025.
    2. Penggabungan data bulanan dan tahunan sesuai ketersediaan sumber.
    3. Penyesuaian satuan produksi ke dalam ton.
    4. Pengelompokan komoditas Cabai Besar,
       Cabai Keriting, dan Cabai Rawit.
    5. Pengolahan data untuk analisis produksi,
       luas panen, dan produktivitas.
    6. Penyimpanan data menggunakan Neon PostgreSQL.
    7. Visualisasi dan analisis melalui Streamlit.

    **Catatan:** Data hasil estimasi dibedakan dari
    data observasi resmi.
    """)
st.markdown(
    '<div id="analisis-otomatis"></div>',
    unsafe_allow_html=True
)
st.divider()
st.header("Analisis Otomatis Produksi Cabai")

if data.empty:
    st.info("Tidak ada data untuk filter yang dipilih.")

else:
    # PRODUKSI BERDASARKAN TAHUN
    produksi_tahunan = (
        data.groupby("tahun")["produksi_ton"]
        .sum()
        .sort_index()
    )

    tahun_tertinggi = produksi_tahunan.idxmax()
    tahun_terendah = produksi_tahunan.idxmin()

    nilai_tertinggi = produksi_tahunan.max()
    nilai_terendah = produksi_tahunan.min()

    # PRODUKSI BERDASARKAN KOMODITAS
    produksi_komoditas = (
        data.groupby("komoditas")["produksi_ton"]
        .sum()
        .sort_values(ascending=False)
    )

    komoditas_tertinggi = produksi_komoditas.idxmax()
    nilai_komoditas = produksi_komoditas.max()

   
# =========================================
# KARTU ANALISIS STATISTIK - PREMIUM
# =========================================

st.subheader("Indikator Analisis Produksi")

col1, col2, col3 = st.columns(3)

# KARTU 1
with col1:
    with st.container(border=True):
        st.metric(
            "Tahun Produksi Tertinggi",
            str(int(tahun_tertinggi))
        )

        st.caption(
            f"Total produksi: {nilai_tertinggi:,.2f} Ton"
        )

# KARTU 2
with col2:
    with st.container(border=True):
        st.metric(
            "Tahun Produksi Terendah",
            str(int(tahun_terendah))
        )

        st.caption(
            f"Total produksi: {nilai_terendah:,.2f} Ton"
        )

# KARTU 3
with col3:
    with st.container(border=True):
        st.metric(
            "Komoditas Produksi Terbesar",
            str(komoditas_tertinggi)
        )

        st.caption(
            f"Total produksi: {nilai_komoditas:,.2f} Ton"
        )

    
# =========================================
# RINGKASAN TEMUAN AKADEMIK
# =========================================

st.subheader("Ringkasan Temuan dan Interpretasi")

with st.container(border=True):

    st.markdown(
        "**Interpretasi Statistik Deskriptif**"
    )

    st.write(
        f"Berdasarkan data yang memenuhi filter analisis, "
        f"produksi cabai tertinggi tercatat pada tahun "
        f"**{int(tahun_tertinggi)}**, dengan total produksi "
        f"sebesar **{nilai_tertinggi:,.2f} ton**."
    )

    st.divider()

    st.write(
        f"Produksi terendah tercatat pada tahun "
        f"**{int(tahun_terendah)}**, dengan total produksi "
        f"sebesar **{nilai_terendah:,.2f} ton**."
    )

    st.divider()

    st.write(
        f"Ditinjau berdasarkan kelompok komoditas, "
        f"**{komoditas_tertinggi}** merupakan komoditas "
        f"dengan total produksi terbesar, yaitu "
        f"**{nilai_komoditas:,.2f} ton** "
        f"pada data yang dianalisis."
    )

    st.caption(
        "Catatan: Temuan ini merupakan hasil analisis "
        "statistik deskriptif berdasarkan data dan filter "
        "yang sedang dipilih. Hasil ini tidak secara "
        "langsung menjelaskan hubungan sebab-akibat."
    )

    # PERUBAHAN PRODUKSI TAHUN AWAL DAN AKHIR
    if len(produksi_tahunan) >= 2:

        produksi_awal = produksi_tahunan.iloc[0]
        produksi_akhir = produksi_tahunan.iloc[-1]

        tahun_awal = produksi_tahunan.index[0]
        tahun_akhir = produksi_tahunan.index[-1]

        if produksi_awal != 0:

            perubahan = (
                (produksi_akhir - produksi_awal)
                / produksi_awal
            ) * 100

            if perubahan > 0:
                keterangan = "meningkat"
            elif perubahan < 0:
                keterangan = "menurun"
            else:
                keterangan = "tidak berubah"

            st.info(
                f"Dari tahun **{tahun_awal}** ke "
                f"**{tahun_akhir}**, produksi "
                f"{keterangan} sebesar "
                f"**{abs(perubahan):.2f}%**."
            )

st.divider()
st.markdown('<div id="analisis-tren-komoditas"></div>', unsafe_allow_html=True)
st.header("Analisis Tren dan Insight Komoditas")

if data.empty:
    st.info("Belum tersedia data untuk dianalisis.")

else:
    tahun_tersedia = sorted(
        data["tahun"].dropna().unique().tolist()
    )

    # MEMBANDINGKAN PRODUKSI AWAL DAN AKHIR
    if len(tahun_tersedia) < 2:
        st.info(
            "Pilih minimal dua tahun untuk melihat "
            "perubahan tren produksi komoditas."
        )

    else:
        tahun_awal = tahun_tersedia[0]
        tahun_akhir = tahun_tersedia[-1]

        produksi_awal = (
            data[data["tahun"] == tahun_awal]
            .groupby("komoditas")["produksi_ton"]
            .sum(min_count=1)
            .rename("Produksi awal (ton)")
        )

        produksi_akhir = (
            data[data["tahun"] == tahun_akhir]
            .groupby("komoditas")["produksi_ton"]
            .sum(min_count=1)
            .rename("Produksi akhir (ton)")
        )

        tren = (
            produksi_awal.to_frame()
            .join(produksi_akhir, how="inner")
            .reset_index()
        )

        if tren.empty:
            st.info(
                "Belum ada data pembanding yang lengkap "
                "untuk komoditas yang dipilih."
            )

        else:
            tren["Perubahan (%)"] = tren.apply(
                lambda row: (
                    (
                        row["Produksi akhir (ton)"]
                        - row["Produksi awal (ton)"]
                    ) / row["Produksi awal (ton)"] * 100
                )
                if row["Produksi awal (ton)"] != 0
                else float("nan"),
                axis=1
            )

            tren = tren.dropna(
                subset=["Perubahan (%)"]
            ).copy()

            if not tren.empty:

                tren["Status tren"] = tren[
                    "Perubahan (%)"
                ].apply(
                    lambda x: (
                        "Meningkat" if x > 0
                        else "Menurun" if x < 0
                        else "Stabil"
                    )
                )

                tren["Label"] = tren[
                    "Perubahan (%)"
                ].map(lambda x: f"{x:+.2f}%")

                st.subheader(
                    f"Perubahan Produksi {tahun_awal}–{tahun_akhir}"
                )

                
                # =====================================
                # GRAFIK PERUBAHAN PRODUKSI - PREMIUM
                # =====================================

                fig_tren = px.bar(
                    tren.sort_values("Perubahan (%)"),

                    x="Perubahan (%)",
                    y="komoditas",

                    color="Status tren",
                    text="Label",

                    orientation="h",

                    color_discrete_map={
                        "Meningkat": "#23764e",
                        "Menurun": "#bd473e",
                        "Stabil": "#aa7b2b"
                    },

                    labels={
                        "komoditas": "Jenis Cabai",
                        "Perubahan (%)": "Perubahan Produksi (%)",
                        "Status tren": "Status Tren"
                    }
                )

                # PENGATURAN BATANG DAN TOOLTIP
                fig_tren.update_traces(
                    textposition="outside",
                    cliponaxis=False,

                    marker_line_color="#FFFFFF",
                    marker_line_width=1.2,

                    hovertemplate=(
                        "Komoditas: %{y}<br>"
                        "Perubahan: %{x:+.2f}%"
                        "<extra></extra>"
                    )
                )

                # PENGATURAN LAYOUT
                fig_tren.update_layout(
                    template="plotly_white",

                    height=420,

                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="#FFFFFF",

                    font=dict(
                        family="Inter, Segoe UI, Arial, sans-serif",
                        size=12,
                        color="#365348"
                    ),

                    hovermode="closest",

                    margin=dict(
                        l=25,
                        r=65,
                        t=65,
                        b=45
                    ),

                    legend=dict(
                        title="Status Tren",
                        orientation="h",
                        yanchor="bottom",
                        y=1.02,
                        xanchor="right",
                        x=1
                    )
                )

                # SUMBU X
                fig_tren.update_xaxes(
                    title="Perubahan Produksi (%)",
                    ticksuffix="%",
                    zeroline=True,
                    zerolinewidth=1.5,
                    zerolinecolor="#9BAFA2",
                    gridcolor="#e9eee8"
                )

                # SUMBU Y
                fig_tren.update_yaxes(
                    title="Komoditas",
                    showgrid=False
                )

                # TAMPILKAN GRAFIK
                st.plotly_chart(
                    fig_tren,
                    use_container_width=True,
                    config={
                        
                        "displaylogo": False,
                        "responsive": True
                    }
                )

             
                # =====================================
                # TABEL PERBANDINGAN PRODUKSI KOMODITAS
                # =====================================

                tabel_tren = tren[
                    [
                        "komoditas",
                        "Produksi awal (ton)",
                        "Produksi akhir (ton)",
                        "Perubahan (%)",
                        "Status tren",
                    ]
                ].rename(
                    columns={
                        "komoditas": "Komoditas",
                        "Produksi awal (ton)": "Produksi Awal (Ton)",
                        "Produksi akhir (ton)": "Produksi Akhir (Ton)",
                        "Perubahan (%)": "Perubahan (%)",
                        "Status tren": "Status Tren",
                    }
                )

                st.dataframe(
                    tabel_tren,
                    use_container_width=True,
                    hide_index=True,
                    height=220,

                    column_config={
                        "Komoditas":
                            st.column_config.TextColumn(
                                "Jenis Komoditas"
                            ),

                        "Produksi Awal (Ton)":
                            st.column_config.NumberColumn(
                                "Produksi Awal (Ton)",
                                format="%.2f"
                            ),

                        "Produksi Akhir (Ton)":
                            st.column_config.NumberColumn(
                                "Produksi Akhir (Ton)",
                                format="%.2f"
                            ),

                        "Perubahan (%)":
                            st.column_config.NumberColumn(
                                "Perubahan (%)",
                                format="%.2f%%"
                            ),

                        "Status Tren":
                            st.column_config.TextColumn(
                                "Status Tren"
                            )
                    }
                )

             
                # =====================================
                # INSIGHT PERUBAHAN PRODUKSI - PREMIUM
                # =====================================

                tertinggi = tren.loc[
                    tren["Perubahan (%)"].idxmax()
                ]

                terendah = tren.loc[
                    tren["Perubahan (%)"].idxmin()
                ]

                st.subheader(
                    "Insight Perubahan Produksi"
                )

                c1, c2 = st.columns(2, gap="large")

                # KARTU PERUBAHAN RELATIF TERTINGGI
                with c1:
                    with st.container(border=True):

                        st.caption(
                            "📈 PERUBAHAN RELATIF TERTINGGI"
                        )

                        st.metric(
                            label="Komoditas",
                            value=str(tertinggi["komoditas"]),
                            delta=f'{tertinggi["Perubahan (%)"]:+.2f}%'
                        )

                        st.caption(
                            f"Periode {int(tahun_awal)}–{int(tahun_akhir)}"
                        )

                # KARTU PERUBAHAN RELATIF TERENDAH
                with c2:
                    with st.container(border=True):

                        st.caption(
                            "📉 PERUBAHAN RELATIF TERENDAH"
                        )

                        st.metric(
                            label="Komoditas",
                            value=str(terendah["komoditas"]),
                            delta=f'{terendah["Perubahan (%)"]:+.2f}%'
                        )

                        st.caption(
                            f"Periode {int(tahun_awal)}–{int(tahun_akhir)}"
                        )

                st.caption(
                    "Interpretasi: Perubahan relatif tertinggi "
                    "menunjukkan persentase perubahan paling besar, "
                    "sedangkan perubahan relatif terendah menunjukkan "
                    "persentase perubahan paling kecil. "
                    "Apabila seluruh komoditas mengalami penurunan, "
                    "nilai tertinggi berarti penurunan paling kecil, "
                    "bukan peningkatan produksi."
                )


    st.divider()

    st.subheader(
        "Perbandingan Produktivitas Komoditas"
    )

    produktivitas_komoditas = (
        data.groupby("komoditas", as_index=False)
        .agg(
            rata_rata_produktivitas=(
                "produktivitas_ton_ha", "mean"
            )
        )
        .dropna(
            subset=["rata_rata_produktivitas"]
        )
        .sort_values(
            "rata_rata_produktivitas",
            ascending=True
        )
    )

    if not produktivitas_komoditas.empty:

        produktivitas_komoditas["Label"] = (
            produktivitas_komoditas[
                "rata_rata_produktivitas"
            ].map(lambda x: f"{x:.2f} ton/ha")
        )

     
        # =========================================
        # GRAFIK PRODUKTIVITAS KOMODITAS - PREMIUM
        # =========================================

        fig_produktivitas = px.bar(
            produktivitas_komoditas,

            x="rata_rata_produktivitas",
            y="komoditas",

            orientation="h",

            color="komoditas",

            text="Label",

            color_discrete_map={
                "Cabai Besar": "#bd473e",
                "Cabai Keriting": "#aa7b2b",
                "Cabai Rawit": "#216653"
            },

            labels={
                "komoditas": "Jenis Cabai",
                "rata_rata_produktivitas":
                    "Produktivitas (Ton/Ha)"
            }
        )

        # PENGATURAN BATANG DAN TOOLTIP
        fig_produktivitas.update_traces(

            textposition="outside",

            cliponaxis=False,

            marker_line_color="#FFFFFF",

            marker_line_width=1.5,

            hovertemplate=(
                "Komoditas: %{y}<br>"
                "Produktivitas: %{x:.2f} Ton/Ha"
                "<extra></extra>"
            )
        )

        # PENGATURAN TAMPILAN GRAFIK
        fig_produktivitas.update_layout(

            template="plotly_white",

            height=420,

            autosize=True,

            paper_bgcolor="rgba(0,0,0,0)",

            plot_bgcolor="#FFFFFF",

            font=dict(
                family="Inter, Segoe UI, Arial, sans-serif",
                size=12,
                color="#365348"
            ),

            showlegend=False,

            margin=dict(
                l=25,
                r=85,
                t=45,
                b=55
            ),

            bargap=0.45
        )

        # PENGATURAN SUMBU X
        fig_produktivitas.update_xaxes(

            title="Produktivitas (Ton/Ha)",

            rangemode="tozero",

            gridcolor="#e9eee8",

            zeroline=False,

            tickformat=".2f"
        )

        # PENGATURAN SUMBU Y
        fig_produktivitas.update_yaxes(

            title="Jenis Komoditas",

            showgrid=False
        )

        # TAMPILKAN GRAFIK
        st.plotly_chart(
            fig_produktivitas,
            use_container_width=True,
            config={
                
                "displaylogo": False,
                "responsive": True
            }
        )

        # =========================================
        # INSIGHT PRODUKTIVITAS KOMODITAS
        # =========================================

        produktivitas_tertinggi = (
            produktivitas_komoditas.loc[
                produktivitas_komoditas[
                    "rata_rata_produktivitas"
                ].idxmax()
            ]
        )

        produktivitas_terendah = (
            produktivitas_komoditas.loc[
                produktivitas_komoditas[
                    "rata_rata_produktivitas"
                ].idxmin()
            ]
        )

        st.subheader(
            "Ringkasan Produktivitas Komoditas"
        )

        col1, col2 = st.columns(2, gap="large")

        # PRODUKTIVITAS TERTINGGI
        with col1:

            with st.container(border=True):

                st.caption(
                    "🏆 PRODUKTIVITAS TERTINGGI"
                )

                st.metric(
                    label="Rata-rata Produktivitas",
                    value=(
                        f"{produktivitas_tertinggi['rata_rata_produktivitas']:.2f} "
                        "Ton/Ha"
                    )
                )

                st.caption(
                    f"Komoditas: "
                    f"{produktivitas_tertinggi['komoditas']}"
                )

        # PRODUKTIVITAS TERENDAH
        with col2:

            with st.container(border=True):

                st.caption(
                    "📊 PRODUKTIVITAS TERENDAH"
                )

                st.metric(
                    label="Rata-rata Produktivitas",
                    value=(
                        f"{produktivitas_terendah['rata_rata_produktivitas']:.2f} "
                        "Ton/Ha"
                    )
                )

                st.caption(
                    f"Komoditas: "
                    f"{produktivitas_terendah['komoditas']}"
                )

        st.caption(
            "Peringkat produktivitas dihitung berdasarkan "
            "rata-rata nilai produktivitas pada data yang "
            "memenuhi filter analisis."
        )

    else:
        st.info(
            "Data produktivitas belum tersedia."
        )

    st.caption(
        "Analisis mengikuti filter tahun, bulan, dan komoditas "
        "yang dipilih. Insight ini menggambarkan tren produksi "
        "dan produktivitas, bukan keuntungan ekonomi atau "
        "rekomendasi tanam."
    )

# =====================================================
# ANALISIS KONTRIBUSI PRODUKSI KOMODITAS
# =====================================================

st.divider()

st.markdown('<div id="kontribusi-komoditas"></div>', unsafe_allow_html=True)
st.header("Analisis Kontribusi Produksi Komoditas")

if data.empty:
    st.info("Data produksi belum tersedia.")

else:
    kontribusi = (
        data.groupby("komoditas", as_index=False)
        .agg(
            total_produksi=(
                "produksi_ton",
                lambda x: x.sum(min_count=1)
            )
        )
        .dropna(subset=["total_produksi"])
    )

    total_produksi_semua = (
        kontribusi["total_produksi"].sum()
    )

    if kontribusi.empty or total_produksi_semua <= 0:

        st.warning(
            "Belum tersedia data produksi yang valid "
            "untuk menghitung kontribusi."
        )

    else:

        kontribusi["persentase"] = (
            kontribusi["total_produksi"]
            / total_produksi_semua
        ) * 100

        kontribusi = kontribusi.sort_values(
            "total_produksi",
            ascending=False
        )

       
        # =========================================
        # GRAFIK KONTRIBUSI - PREMIUM DONUT
        # =========================================

        st.subheader(
            "Persentase Kontribusi Produksi"
        )

        fig_kontribusi = px.pie(
            kontribusi,

            names="komoditas",
            values="total_produksi",

            hole=0.62,

            color="komoditas",

            color_discrete_map={
                "Cabai Besar": "#bd473e",
                "Cabai Keriting": "#aa7b2b",
                "Cabai Rawit": "#216653"
            }
        )

        # PENGATURAN DIAGRAM
        fig_kontribusi.update_traces(

            sort=False,

            direction="clockwise",

            textposition="inside",

            textinfo="percent",

            textfont=dict(
                size=13,
                color="#FFFFFF"
            ),

            marker=dict(
                line=dict(
                    color="#FFFFFF",
                    width=3
                )
            ),

            hovertemplate=(
                "<b>%{label}</b><br>"
                "Produksi: %{value:,.2f} Ton<br>"
                "Kontribusi: %{percent}"
                "<extra></extra>"
            )
        )

        # PENGATURAN LAYOUT
        fig_kontribusi.update_layout(

            template="plotly_white",

            height=460,

            paper_bgcolor="rgba(0,0,0,0)",

            plot_bgcolor="#FFFFFF",

            font=dict(
                family="Inter, Segoe UI, Arial, sans-serif",
                size=12,
                color="#365348"
            ),

            showlegend=True,

            legend=dict(
                title="Jenis Komoditas",
                orientation="h",
                yanchor="bottom",
                y=-0.12,
                xanchor="center",
                x=0.5
            ),

            margin=dict(
                l=25,
                r=25,
                t=35,
                b=80
            ),

            annotations=[
                dict(
                    text=(
                        f"<b>{total_produksi_semua:,.0f}</b>"
                        "<br>Total Produksi<br>(Ton)"
                    ),
                    x=0.5,
                    y=0.5,
                    showarrow=False,
                    font=dict(
                        size=15,
                        color="#18372f"
                    )
                )
            ]
        )

        # TAMPILKAN GRAFIK
        st.plotly_chart(
            fig_kontribusi,
            use_container_width=True,
            config={
                
                "displaylogo": False,
                "responsive": True
            }
        )

        # =========================================
        # KARTU STATISTIK KONTRIBUSI - PREMIUM
        # =========================================

        tertinggi_kontribusi = kontribusi.iloc[0]

        col1, col2, col3 = st.columns(
            3,
            gap="large"
        )

        # KARTU 1
        with col1:

            with st.container(border=True):

                st.caption("TOTAL PRODUKSI")

                st.metric(
                    "Seluruh Komoditas",
                    f"{total_produksi_semua:,.2f} Ton"
                )

        # KARTU 2
        with col2:

            with st.container(border=True):

                st.caption("KONTRIBUTOR TERBESAR")

                st.metric(
                    "Jenis Komoditas",
                    str(tertinggi_kontribusi["komoditas"])
                )

        # KARTU 3
        with col3:

            with st.container(border=True):

                st.caption("PERSENTASE KONTRIBUSI")

                st.metric(
                    "Kontribusi Terbesar",
                    f'{tertinggi_kontribusi["persentase"]:.2f}%'
                )

     
        # =========================================
        # TABEL KONTRIBUSI KOMODITAS - PREMIUM
        # =========================================

        st.subheader(
            "Peringkat dan Rincian Kontribusi Komoditas"
        )

        tabel_kontribusi = kontribusi[
            [
                "komoditas",
                "total_produksi",
                "persentase"
            ]
        ].rename(
            columns={
                "komoditas": "Komoditas",
                "total_produksi": "Total Produksi (Ton)",
                "persentase": "Kontribusi (%)"
            }
        )

        # MENAMBAHKAN PERINGKAT
        tabel_kontribusi.insert(
            0,
            "Peringkat",
            range(1, len(tabel_kontribusi) + 1)
        )

        # TAMPILKAN TABEL
        st.dataframe(

            tabel_kontribusi,

            use_container_width=True,

            hide_index=True,

            height=220,

            column_config={

                "Peringkat":
                    st.column_config.NumberColumn(
                        "Peringkat",
                        format="%d"
                    ),

                "Komoditas":
                    st.column_config.TextColumn(
                        "Jenis Komoditas"
                    ),

                "Total Produksi (Ton)":
                    st.column_config.NumberColumn(
                        "Total Produksi (Ton)",
                        format="%.2f"
                    ),

                "Kontribusi (%)":
                    st.column_config.NumberColumn(
                        "Kontribusi (%)",
                        format="%.2f%%"
                    )
            }
        )

     
        # =========================================
        # RINGKASAN KONTRIBUSI - AKADEMIK
        # =========================================

        st.subheader(
            "Interpretasi Kontribusi Produksi"
        )

        with st.container(border=True):

            st.markdown(
                "**Ringkasan Temuan Statistik**"
            )

            st.write(
                f"Berdasarkan data produksi yang memenuhi "
                f"filter analisis, komoditas "
                f"**{tertinggi_kontribusi['komoditas']}** "
                f"memiliki kontribusi produksi terbesar."
            )

            st.write(
                f"Total produksinya mencapai "
                f"**{tertinggi_kontribusi['total_produksi']:,.2f} ton**, "
                f"dengan persentase kontribusi sebesar "
                f"**{tertinggi_kontribusi['persentase']:.2f}%** "
                f"dari keseluruhan produksi komoditas "
                f"yang dianalisis."
            )

            st.divider()

            st.caption(
                "Metodologi: Persentase kontribusi dihitung "
                "dengan membandingkan total produksi setiap "
                "komoditas terhadap total produksi seluruh "
                "komoditas dalam data yang sedang difilter."
            )

# =====================================================
# ANALISIS PRODUKTIVITAS DAN LUAS PANEN
# =====================================================

st.divider()

st.markdown('<div id="produktivitas-lahan"></div>', unsafe_allow_html=True)
st.header("Analisis Produktivitas dan Efisiensi Luas Panen")

if data.empty:
    st.info("Belum tersedia data untuk dianalisis.")

else:
    analisis_lahan = data.copy()

    # MENYESUAIKAN NAMA KOLOM LUAS PANEN
    if "luas_panen_ha" in analisis_lahan.columns:
        kolom_luas = "luas_panen_ha"
    elif "luas_lahan_ha" in analisis_lahan.columns:
        kolom_luas = "luas_lahan_ha"
    else:
        st.error("Kolom luas panen tidak ditemukan.")
        st.stop()

    # KONVERSI NUMERIK
    analisis_lahan["luas_analisis"] = pd.to_numeric(
        analisis_lahan[kolom_luas],
        errors="coerce"
    )

    analisis_lahan["produksi_analisis"] = pd.to_numeric(
        analisis_lahan["produksi_ton"],
        errors="coerce"
    )

    analisis_lahan = analisis_lahan.dropna(
        subset=["luas_analisis", "produksi_analisis"]
    )

    analisis_lahan = analisis_lahan[
        (analisis_lahan["luas_analisis"] > 0) &
        (analisis_lahan["produksi_analisis"] >= 0)
    ]

    if analisis_lahan.empty:
        st.warning(
            "Tidak tersedia data luas panen dan produksi "
            "yang valid untuk menghitung produktivitas."
        )

    else:

        # =============================================
        # RINGKASAN PRODUKTIVITAS
        # =============================================

        total_luas_analisis = (
            analisis_lahan["luas_analisis"].sum()
        )

        total_produksi_analisis = (
            analisis_lahan["produksi_analisis"].sum()
        )

        produktivitas_tertimbang = (
            total_produksi_analisis /
            total_luas_analisis
        )

        st.subheader("Ringkasan Produktivitas")

        p1, p2, p3 = st.columns(3)

        p1.metric(
            "Total Luas Panen",
            f"{total_luas_analisis:,.2f} Ha"
        )

        p2.metric(
            "Total Produksi",
            f"{total_produksi_analisis:,.2f} Ton"
        )

        p3.metric(
            "Produktivitas Tertimbang",
            f"{produktivitas_tertimbang:,.2f} Ton/Ha"
        )

        # =============================================
        # PRODUKTIVITAS BERDASARKAN KOMODITAS
        # =============================================

        st.subheader(
            "Produktivitas Berdasarkan Komoditas"
        )

        produktivitas_lahan = (
            analisis_lahan.groupby(
                "komoditas",
                as_index=False
            )
            .agg(
                total_luas=(
                    "luas_analisis", "sum"
                ),
                total_produksi=(
                    "produksi_analisis", "sum"
                )
            )
        )

        produktivitas_lahan = produktivitas_lahan[
            produktivitas_lahan["total_luas"] > 0
        ].copy()

        produktivitas_lahan[
            "produktivitas_tertimbang"
        ] = (
            produktivitas_lahan["total_produksi"] /
            produktivitas_lahan["total_luas"]
        )

        produktivitas_lahan = (
            produktivitas_lahan.sort_values(
                "produktivitas_tertimbang",
                ascending=False
            )
        )

       
        # =========================================
        # GRAFIK PRODUKTIVITAS KOMODITAS - PREMIUM
        # =========================================

        fig_lahan = px.bar(
            produktivitas_lahan,

            x="komoditas",
            y="produktivitas_tertimbang",

            color="komoditas",

            text="produktivitas_tertimbang",

            category_orders={
                "komoditas": [
                    "Cabai Besar",
                    "Cabai Keriting",
                    "Cabai Rawit"
                ]
            },

            color_discrete_map={
                "Cabai Besar": "#bd473e",
                "Cabai Keriting": "#aa7b2b",
                "Cabai Rawit": "#216653"
            },

            labels={
                "komoditas": "Jenis Komoditas",
                "produktivitas_tertimbang":
                    "Produktivitas (Ton/Ha)"
            }
        )

        # LABEL ANGKA
        fig_lahan.update_traces(

            texttemplate="%{y:.2f} Ton/Ha",

            textposition="outside",

            cliponaxis=False,

            marker_line_color="#FFFFFF",

            marker_line_width=1.5,

            hovertemplate=(
                "Komoditas: %{x}<br>"
                "Produktivitas: %{y:.2f} Ton/Ha"
                "<extra></extra>"
            )
        )

        # PENGATURAN LAYOUT
        fig_lahan.update_layout(

            template="plotly_white",

            height=440,

            autosize=True,

            paper_bgcolor="rgba(0,0,0,0)",

            plot_bgcolor="#FFFFFF",

            font=dict(
                family="Inter, Segoe UI, Arial, sans-serif",
                size=12,
                color="#365348"
            ),

            showlegend=False,

            margin=dict(
                l=45,
                r=35,
                t=35,
                b=65
            ),

            bargap=0.40
        )

        # SUMBU X
        fig_lahan.update_xaxes(
            title="Jenis Komoditas",
            showgrid=False,
            linecolor="#dce6dd"
        )

        # SUMBU Y
        fig_lahan.update_yaxes(
            title="Produktivitas (Ton/Ha)",
            rangemode="tozero",
            gridcolor="#e9eee8",
            zeroline=False,
            tickformat=".2f"
        )

        # TAMPILKAN GRAFIK
        st.plotly_chart(
            fig_lahan,
            use_container_width=True,
            config={
                
                "displaylogo": False,
                "responsive": True
            }
        )

     
        # =============================================
        # PERINGKAT PRODUKTIVITAS - PREMIUM TABLE
        # =============================================

        st.subheader(
            "Peringkat Produktivitas Komoditas"
        )

        st.caption(
            "Urutan berdasarkan produktivitas tertimbang "
            "tertinggi hingga terendah."
        )

        # MENYIAPKAN DATA TABEL
        tabel_produktivitas = (
            produktivitas_lahan[
                [
                    "komoditas",
                    "total_luas",
                    "total_produksi",
                    "produktivitas_tertimbang"
                ]
            ]
            .rename(
                columns={
                    "komoditas": "Komoditas",
                    "total_luas": "Total Luas Panen (Ha)",
                    "total_produksi": "Total Produksi (Ton)",
                    "produktivitas_tertimbang":
                        "Produktivitas (Ton/Ha)"
                }
            )
            .reset_index(drop=True)
        )

        # MENAMBAHKAN NOMOR PERINGKAT
        tabel_produktivitas.insert(
            0,
            "Peringkat",
            range(1, len(tabel_produktivitas) + 1)
        )

        # MENAMPILKAN TABEL
        st.dataframe(

            tabel_produktivitas,

            use_container_width=True,

            hide_index=True,

            height=260,

            column_config={

                "Peringkat":
                    st.column_config.NumberColumn(
                        "Peringkat",
                        format="%d"
                    ),

                "Komoditas":
                    st.column_config.TextColumn(
                        "Jenis Komoditas"
                    ),

                "Total Luas Panen (Ha)":
                    st.column_config.NumberColumn(
                        "Total Luas Panen (Ha)",
                        format="%.2f"
                    ),

                "Total Produksi (Ton)":
                    st.column_config.NumberColumn(
                        "Total Produksi (Ton)",
                        format="%.2f"
                    ),

                "Produktivitas (Ton/Ha)":
                    st.column_config.NumberColumn(
                        "Produktivitas (Ton/Ha)",
                        format="%.2f"
                    )
            }
        )
 # =================================================
        # TAHAP 5.10C - PRODUKTIVITAS TAHUNAN
        # =================================================

        st.subheader(
            "Perkembangan Produktivitas Tahunan"
        )

        tahunan_lahan = (
            analisis_lahan.groupby(
                ["tahun", "komoditas"],
                as_index=False
            )
            .agg(
                total_luas=(
                    "luas_analisis", "sum"
                ),
                total_produksi=(
                    "produksi_analisis", "sum"
                )
            )
        )

        tahunan_lahan = tahunan_lahan[
            tahunan_lahan["total_luas"] > 0
        ].copy()

        if not tahunan_lahan.empty:

            tahunan_lahan[
                "produktivitas_tertimbang"
            ] = (
                tahunan_lahan["total_produksi"] /
                tahunan_lahan["total_luas"]
            )

            tahunan_lahan = tahunan_lahan.sort_values(
                ["tahun", "komoditas"]
            )

            fig_tahunan_lahan = px.line(
                tahunan_lahan,

                x="tahun",
                y="produktivitas_tertimbang",

                color="komoditas",
                markers=True,

                category_orders={
                    "komoditas": [
                        "Cabai Besar",
                        "Cabai Keriting",
                        "Cabai Rawit"
                    ]
                },

                color_discrete_map={
                    "Cabai Besar": "#bd473e",
                    "Cabai Keriting": "#aa7b2b",
                    "Cabai Rawit": "#216653"
                },

                labels={
                    "tahun": "Tahun",
                    "produktivitas_tertimbang":
                        "Produktivitas (Ton/Ha)",
                    "komoditas": "Jenis Komoditas"
                }
            )

            fig_tahunan_lahan.update_traces(
                line=dict(width=3),

                marker=dict(
                    size=8,
                    line=dict(
                        width=1.5,
                        color="#FFFFFF"
                    )
                ),

                hovertemplate=(
                    "Tahun: %{x}<br>"
                    "Produktivitas: %{y:.2f} Ton/Ha"
                    "<extra>%{fullData.name}</extra>"
                )
            )

            fig_tahunan_lahan.update_layout(
                template="plotly_white",

                height=460,

                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="#FFFFFF",

                font=dict(
                    family="Inter, Segoe UI, Arial, sans-serif",
                    size=12,
                    color="#365348"
                ),

                hovermode="x unified",

                margin=dict(
                    l=45,
                    r=25,
                    t=40,
                    b=55
                ),

                legend=dict(
                    title="Jenis Komoditas",
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1
                ),

                xaxis=dict(
                    title="Tahun",
                    dtick=1,
                    showgrid=False,
                    linecolor="#dce6dd"
                ),

                yaxis=dict(
                    title="Produktivitas (Ton/Ha)",
                    rangemode="tozero",
                    gridcolor="#e9eee8",
                    zeroline=False,
                    tickformat=".2f"
                )
            )

            st.plotly_chart(
                fig_tahunan_lahan,
                use_container_width=True,
                config={
                    
                    "displaylogo": False,
                    "responsive": True
                }
            )

        else:

            st.info(
                "Data produktivitas tahunan belum tersedia."
            )


        # =================================================
        # TAHAP 5.10D - INSIGHT PRODUKTIVITAS
        # =================================================

        st.subheader(
            "Insight Produktivitas Lahan"
        )

        if not produktivitas_lahan.empty:

            komoditas_terbaik = (
                produktivitas_lahan.iloc[0]
            )

            komoditas_terendah = (
                produktivitas_lahan.iloc[-1]
            )

            i1, i2 = st.columns(2, gap="large")

            # PRODUKTIVITAS TERTINGGI
            with i1:

                with st.container(border=True):

                    st.caption(
                        "PRODUKTIVITAS TERTINGGI"
                    )

                    st.metric(
                        label="Produktivitas Tertimbang",
                        value=(
                            f"{komoditas_terbaik['produktivitas_tertimbang']:.2f} "
                            "Ton/Ha"
                        )
                    )

                    st.caption(
                        f"Komoditas: "
                        f"{komoditas_terbaik['komoditas']}"
                    )

            # PRODUKTIVITAS TERENDAH
            with i2:

                with st.container(border=True):

                    st.caption(
                        "PRODUKTIVITAS TERENDAH"
                    )

                    st.metric(
                        label="Produktivitas Tertimbang",
                        value=(
                            f"{komoditas_terendah['produktivitas_tertimbang']:.2f} "
                            "Ton/Ha"
                        )
                    )

                    st.caption(
                        f"Komoditas: "
                        f"{komoditas_terendah['komoditas']}"
                    )

            # INTERPRETASI AKADEMIK
            st.subheader(
                "Interpretasi Produktivitas"
            )

            with st.container(border=True):

                st.write(
                    f"Berdasarkan data yang memenuhi filter "
                    f"analisis, komoditas "
                    f"**{komoditas_terbaik['komoditas']}** "
                    f"memiliki produktivitas tertimbang "
                    f"tertinggi sebesar "
                    f"**{komoditas_terbaik['produktivitas_tertimbang']:.2f} Ton/Ha**."
                )

                st.write(
                    f"Sementara itu, komoditas "
                    f"**{komoditas_terendah['komoditas']}** "
                    f"memiliki produktivitas tertimbang "
                    f"terendah sebesar "
                    f"**{komoditas_terendah['produktivitas_tertimbang']:.2f} Ton/Ha**."
                )

                st.caption(
                    "Metodologi: Produktivitas tertimbang "
                    "dihitung dengan membagi total produksi "
                    "terhadap total luas panen. Indikator ini "
                    "menggambarkan hasil produksi per hektare, "
                    "bukan efisiensi biaya maupun keuntungan."
                )


# =====================================================
# MENYIAPKAN DATA UNTUK RINGKASAN DAN EXPORT
# =====================================================

# Membuat salinan data berdasarkan filter dashboard
export_df = data.copy()

# Mendeteksi kolom luas panen secara otomatis
if "luas_panen_ha" in export_df.columns:
    area_col = "luas_panen_ha"

elif "luas_lahan_ha" in export_df.columns:
    area_col = "luas_lahan_ha"

else:
    area_col = None

# -----------------------------------------
# RINGKASAN PRODUKSI TAHUNAN
# -----------------------------------------

ringkasan_tahunan = (
    export_df.groupby("tahun", as_index=False)
    .agg(
        total_produksi_ton=(
            "produksi_ton",
            lambda x: x.sum(min_count=1)
        )
    )
)

# Tambahkan luas panen dan produktivitas
if area_col and area_col in export_df.columns:

    luas_tahunan = (
        export_df.groupby("tahun", as_index=False)
        .agg(
            total_luas_ha=(
                area_col,
                lambda x: x.sum(min_count=1)
            )
        )
    )

    ringkasan_tahunan = ringkasan_tahunan.merge(
        luas_tahunan,
        on="tahun",
        how="left"
    )

    ringkasan_tahunan["produktivitas_ton_ha"] = (
        ringkasan_tahunan["total_produksi_ton"] /
        ringkasan_tahunan["total_luas_ha"].where(
            ringkasan_tahunan["total_luas_ha"] > 0
        )
    )


# -----------------------------------------
# RINGKASAN PRODUKSI KOMODITAS
# -----------------------------------------

ringkasan_komoditas = (
    export_df.groupby("komoditas", as_index=False)
    .agg(
        total_produksi_ton=(
            "produksi_ton",
            lambda x: x.sum(min_count=1)
        )
    )
    .sort_values(
        "total_produksi_ton",
        ascending=False
    )
)

# Tambahkan luas panen dan produktivitas
if area_col and area_col in export_df.columns:

    luas_komoditas = (
        export_df.groupby("komoditas", as_index=False)
        .agg(
            total_luas_ha=(
                area_col,
                lambda x: x.sum(min_count=1)
            )
        )
    )

    ringkasan_komoditas = ringkasan_komoditas.merge(
        luas_komoditas,
        on="komoditas",
        how="left"
    )

    ringkasan_komoditas["produktivitas_ton_ha"] = (
        ringkasan_komoditas["total_produksi_ton"] /
        ringkasan_komoditas["total_luas_ha"].where(
            ringkasan_komoditas["total_luas_ha"] > 0
        )
    )

# =====================================================
# EXPORT EXCEL
# =====================================================

excel_buffer = io.BytesIO()
excel_data = export_df.copy()

# Menghilangkan informasi timezone agar Excel kompatibel
for col in excel_data.columns:
    try:
        if excel_data[col].dt.tz is not None:
            excel_data[col] = (
                excel_data[col].dt.tz_localize(None)
            )
    except (AttributeError, TypeError):
        pass

with pd.ExcelWriter(
    excel_buffer,
    engine="openpyxl"
) as writer:

    excel_data.to_excel(
        writer,
        sheet_name="Data Produksi",
        index=False
    )

    ringkasan_tahunan.to_excel(
        writer,
        sheet_name="Ringkasan Tahunan",
        index=False
    )

    ringkasan_komoditas.to_excel(
        writer,
        sheet_name="Ringkasan Komoditas",
        index=False
    )

    # Format setiap worksheet
    for sheet in writer.sheets.values():

        sheet.freeze_panes = "A2"
        sheet.auto_filter.ref = sheet.dimensions

        for column_cells in sheet.columns:

            max_length = max(
                len(str(cell.value or ""))
                for cell in column_cells
            )

            letter = column_cells[0].column_letter

            sheet.column_dimensions[letter].width = min(
                max_length + 3,
                35
            )

excel_buffer.seek(0)

# =====================================================
# EXPORT PDF
# =====================================================

pdf_buffer = io.BytesIO()

doc = SimpleDocTemplate(
    pdf_buffer,
    pagesize=landscape(A4),
    rightMargin=1.5 * cm,
    leftMargin=1.5 * cm,
    topMargin=1.5 * cm,
    bottomMargin=1.5 * cm
)

styles = getSampleStyleSheet()
story = []

# Judul laporan
story.append(
    Paragraph(
        "LAPORAN PRODUKSI CABAI",
        styles["Title"]
    )
)

story.append(
    Paragraph(
        "Kabupaten Simalungun",
        styles["Heading2"]
    )
)

story.append(Spacer(1, 10))

story.append(
    Paragraph(
        "Tanggal laporan: " +
        datetime.now().strftime("%d-%m-%Y %H:%M"),
        styles["Normal"]
    )
)

tahun_dipilih = sorted(
    export_df["tahun"].dropna().unique().tolist()
)

komoditas_dipilih = sorted(
    export_df["komoditas"].dropna().unique().tolist()
)

story.append(
    Paragraph(
        "Tahun: " + html.escape(
            ", ".join(map(str, tahun_dipilih))
        ),
        styles["Normal"]
    )
)

story.append(
    Paragraph(
        "Komoditas: " + html.escape(
            ", ".join(map(str, komoditas_dipilih))
        ),
        styles["Normal"]
    )
)

story.append(Spacer(1, 18))

# Ringkasan utama
total_produksi = export_df[
    "produksi_ton"
].sum(min_count=1)

total_luas = (
    export_df[area_col].sum(min_count=1)
    if area_col else None
)

story.append(
    Paragraph(
        "RINGKASAN DATA PRODUKSI",
        styles["Heading2"]
    )
)

summary_data = [
    ["Indikator", "Nilai"],
    [
        "Total produksi",
        f"{total_produksi:,.2f} ton"
    ],
    [
        "Total luas lahan",
        f"{total_luas:,.2f} ha"
        if pd.notna(total_luas) else "Tidak tersedia"
    ],
    [
        "Jumlah tahun",
        str(len(tahun_dipilih))
    ],
    [
        "Jumlah komoditas",
        str(len(komoditas_dipilih))
    ]
]

summary_table = Table(
    summary_data,
    colWidths=[6 * cm, 9 * cm]
)

summary_table.setStyle(
    TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0),
         colors.HexColor("#174A7E")),
        ("TEXTCOLOR", (0, 0), (-1, 0),
         colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5,
         colors.grey),
        ("PADDING", (0, 0), (-1, -1), 8),
        ("FONTNAME", (0, 0), (-1, 0),
         "Helvetica-Bold"),
        ("VALIGN", (0, 0), (-1, -1),
         "MIDDLE")
    ])
)

story.append(summary_table)
story.append(Spacer(1, 20))

# Fungsi tabel PDF
def buat_tabel_pdf(frame):

    rows = [list(frame.columns)]

    for row in frame.itertuples(index=False, name=None):

        values = []

        for value in row:

            if pd.isna(value):
                values.append("-")

            elif isinstance(value, (int, float)):
                values.append(f"{value:,.2f}")

            else:
                values.append(str(value))

        rows.append(values)

    usable_width = landscape(A4)[0] - 3 * cm

    widths = [
        usable_width / len(frame.columns)
    ] * len(frame.columns)

    table = Table(
        rows,
        colWidths=widths,
        repeatRows=1
    )

    table.setStyle(
        TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0),
             colors.HexColor("#174A7E")),
            ("TEXTCOLOR", (0, 0), (-1, 0),
             colors.white),
            ("GRID", (0, 0), (-1, -1),
             0.5, colors.grey),
            ("PADDING", (0, 0), (-1, -1), 7),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1),
             "MIDDLE"),
            ("FONTNAME", (0, 0), (-1, 0),
             "Helvetica-Bold")
        ])
    )

    return table

# Tabel produksi tahunan
story.append(
    Paragraph(
        "RINGKASAN PRODUKSI TAHUNAN",
        styles["Heading2"]
    )
)

story.append(
    buat_tabel_pdf(ringkasan_tahunan)
)

story.append(Spacer(1, 20))

# Tabel produksi komoditas
story.append(
    Paragraph(
        "PRODUKSI BERDASARKAN KOMODITAS",
        styles["Heading2"]
    )
)

story.append(
    buat_tabel_pdf(ringkasan_komoditas)
)

story.append(Spacer(1, 20))


story.append(
    Paragraph(
        "Sumber: Badan Pusat Statistik (BPS). "
        "Data yang disajikan merupakan gabungan data "
        "bulanan dan tahunan BPS. Laporan disusun "
        "berdasarkan filter dashboard yang dipilih "
        "pengguna. Produktivitas tertimbang dihitung "
        "dari total produksi dibagi total luas panen.",
        styles["Italic"]
    )
)

doc.build(story)

pdf_buffer.seek(0)

# =================================================
# DOWNLOAD LAPORAN - PROFESSIONAL
# =================================================

st.divider()

st.markdown('<div id="unduh-laporan"></div>', unsafe_allow_html=True)
st.header("Unduh Laporan Penelitian")

st.caption(
    "Unduh hasil analisis berdasarkan filter data "
    "yang sedang aktif pada dashboard."
)

col_pdf, col_excel = st.columns(
    2,
    gap="large"
)

# DOWNLOAD PDF
with col_pdf:

    with st.container(border=True):

        st.markdown("### Laporan PDF")

        st.caption(
            "Laporan penelitian berisi ringkasan statistik, "
            "produksi tahunan, dan kontribusi komoditas."
        )

        st.download_button(
            label="Unduh laporan PDF",

            data=pdf_buffer.getvalue(),

            file_name="laporan_produksi_cabai_simalungun.pdf",

            mime="application/pdf",

            use_container_width=True,

            key="download_laporan_pdf"
        )


# DOWNLOAD EXCEL
with col_excel:

    with st.container(border=True):

        st.markdown("### Data Excel")

        st.caption(
            "Data produksi, ringkasan tahunan, dan "
            "ringkasan komoditas dalam format Excel."
        )

        st.download_button(
            label="Unduh data Excel",

            data=excel_buffer.getvalue(),

            file_name="data_produksi_cabai_simalungun.xlsx",

            mime=(
                "application/vnd.openxmlformats-officedocument."
                "spreadsheetml.sheet"
            ),

            use_container_width=True,

            key="download_laporan_excel"
        )


# =================================================
# REFRESH DATA NEON
# =================================================

if st.sidebar.button(
    "Muat ulang data",
    use_container_width=True
):

    st.cache_data.clear()
    st.rerun()


st.markdown('<div style="margin-top:24px;border-top:1px solid #dde6db;padding-top:16px;color:#60736b;font-size:12px;">Simalungun Data Pertanian &nbsp;·&nbsp; Produksi cabai 2021–2025 &nbsp;·&nbsp; BPS / SPH-SBS</div>', unsafe_allow_html=True)

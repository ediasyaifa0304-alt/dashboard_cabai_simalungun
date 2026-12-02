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

from pathlib import Path
import math

st.set_page_config(page_title="Simalungun | Statistik Cabai", page_icon="🌶️", layout="wide", initial_sidebar_state="expanded")
st.markdown(r"""<style>
:root {color-scheme:light; --ink:#222d2b; --muted:#64716c; --accent:#337365; --edge:#e5e7e2;}
.stApp,[data-testid="stAppViewContainer"] {background:radial-gradient(ellipse at 100% 0%,#e3ece4 0%,transparent 34%),radial-gradient(ellipse at 0% 95%,#f0e6d6 0%,transparent 35%),#f5f6f2 !important;color:var(--ink)!important;}
[data-testid="stHeader"] {background:transparent!important;}
.block-container {max-width:1510px;padding:2.9rem 2.5rem 2rem;}
[data-testid="stMainBlockContainer"], [data-testid="stSidebar"] {font-family:"Inter","Segoe UI",system-ui,sans-serif;}
[data-testid="stMainBlockContainer"] h1,[data-testid="stMainBlockContainer"] h2,[data-testid="stMainBlockContainer"] h3 {color:var(--ink)!important;font-weight:680!important;letter-spacing:-.045em;line-height:1.22;}
[data-testid="stMainBlockContainer"] h2 {font-size:1.48rem;} [data-testid="stMainBlockContainer"] h3 {font-size:1.08rem;}
[data-testid="stMainBlockContainer"] p {color:#46544e;line-height:1.6;} [data-testid="stMainBlockContainer"] [data-testid="stCaptionContainer"] p {color:#64716c;font-size:.82rem;}
[data-testid="stMainBlockContainer"] a {color:#27695a;} hr{border-color:#e1e6de!important;margin:.65rem 0!important;}
/* Sidebar: native selectable navigation, not scroll anchors. */
section[data-testid="stSidebar"] {background:#fdfdfa!important;border-right:1px solid #e3e7df;box-shadow:4px 0 24px #263f2610;}
section[data-testid="stSidebar"] > div {background:transparent!important;}
section[data-testid="stSidebar"] [data-testid="stSidebarContent"] {padding-top:.25rem;}
section[data-testid="stSidebar"] p,section[data-testid="stSidebar"] label,section[data-testid="stSidebar"] h1,section[data-testid="stSidebar"] h2,section[data-testid="stSidebar"] h3{color:#34463d!important;}
.brand {font-size:17px;font-weight:760;line-height:1.22;letter-spacing:-.65px;color:#233c33;} .brand-sub{font-size:11px;color:#6f7b72;margin-top:4px;line-height:1.45;}
.side-section {font-size:10px;letter-spacing:1.7px;font-weight:750;color:#728077;margin:5px 0 2px;}
section[data-testid="stSidebar"] [role="radiogroup"] {gap:3px;}
section[data-testid="stSidebar"] [data-testid="stRadio"] label[data-baseweb="radio"] {position:relative;min-height:40px;padding:7px 10px;margin:0;border:1px solid transparent;border-radius:9px;transition:background .17s,transform .17s;cursor:pointer;}
section[data-testid="stSidebar"] [data-testid="stRadio"] label[data-baseweb="radio"] > div:first-child {position:absolute;opacity:0;width:1px;height:1px;overflow:hidden;}
section[data-testid="stSidebar"] [data-testid="stRadio"] label[data-baseweb="radio"] p{font-size:13px;font-weight:570;white-space:normal;}
section[data-testid="stSidebar"] [data-testid="stRadio"] label[data-baseweb="radio"]:hover {background:#edf2ec;transform:translateX(2px);}
section[data-testid="stSidebar"] [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) {background:#dfebe1;border-color:#cbded0;box-shadow:inset 3px 0 #377565;}
section[data-testid="stSidebar"] [data-testid="stRadio"] label[data-baseweb="radio"]:has(input:checked) p{color:#225746!important;font-weight:720;}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:focus-within{outline:2px solid #387765;outline-offset:1px;}
section[data-testid="stSidebar"] [data-baseweb="select"] > div {background:#fff!important;border:1px solid #dce3da!important;border-radius:9px;color:#25392f!important;}
section[data-testid="stSidebar"] [data-baseweb="select"] input{color:#25392f!important;} section[data-testid="stSidebar"] [data-baseweb="tag"]{background:#e6eee5!important;border-radius:6px;} section[data-testid="stSidebar"] [data-baseweb="tag"] span{color:#285947!important;}
section[data-testid="stSidebar"] [data-testid="stWidgetLabel"] p {font-weight:630;font-size:12px;}
/* Hierarchy and surfaces */
.page-top{display:flex;justify-content:space-between;align-items:flex-end;gap:16px;margin-bottom:4px;}
.crumb{font-size:11px;letter-spacing:.2px;color:#6c7a70;margin-bottom:10px;}.crumb strong{color:#38705d;}
.page-title{font-size:clamp(24px,3.1vw,35px);font-weight:740;line-height:1.15;letter-spacing:-1.45px;color:#24372e;}
.page-sub{font-size:13px;color:#66756b;margin-top:7px;line-height:1.5;}
.period-chip{background:#fff9;border:1px solid #dce4d9;border-radius:12px;padding:9px 13px;font-size:11px;color:#617267;white-space:nowrap;}.period-chip b{display:block;font-size:12px;color:#2f5b49;margin-top:3px;}
.kpi-grid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:15px;}
.kpi-card{min-height:155px;position:relative;overflow:hidden;background:#fff;border:1px solid #e2e7df;border-radius:16px;padding:16px 17px 13px;box-shadow:0 5px 18px #2f4d2d07;animation:rise .4s ease both;transition:transform .2s,box-shadow .2s;}
.kpi-card:nth-child(2){animation-delay:.07s}.kpi-card:nth-child(3){animation-delay:.14s}.kpi-card:hover{transform:translateY(-3px);box-shadow:0 9px 24px #2f4d2d16;}
.kpi-top{display:flex;align-items:center;gap:9px;}.kpi-icon{display:grid;place-items:center;flex:none;width:33px;height:33px;border-radius:10px;background:#e5efe7;color:#32715c;}.kpi-icon svg{width:19px;height:19px;}.kpi-card.red .kpi-icon{background:#f8eae5;color:#b75242;}.kpi-card.gold .kpi-icon{background:#f6eedc;color:#9d7637;}
.kpi-label{font-size:12px;color:#5b6a62;font-weight:630;}.kpi-value{font-size:clamp(20px,2.75vw,34px);color:#24372e;letter-spacing:-1.1px;font-weight:730;line-height:1.3;margin:12px 0 3px;font-variant-numeric:tabular-nums;overflow-wrap:anywhere;}.kpi-unit{font-size:12px;letter-spacing:0;font-weight:500;color:#6c7b71;}.kpi-note{font-size:10.5px;color:#69756c;line-height:1.35;}.kpi-foot{display:flex;gap:5px;align-items:center;justify-content:space-between;margin-top:8px;}.sparkline{width:77px;height:27px;flex:none;}
[data-testid="stMetric"] {background:#fff!important;border:1px solid #e2e7df!important;border-radius:13px!important;padding:14px!important;min-height:98px;}
[data-testid="stMetricLabel"] p{font-size:12px!important;color:#637168!important;} [data-testid="stMetricValue"],[data-testid="stMetricValue"] > div{color:#24372e!important;font-weight:700!important;font-size:clamp(1.12rem,2.1vw,1.65rem)!important;letter-spacing:-.45px;}
[data-testid="stPlotlyChart"]{background:#fff!important;border:1px solid #e2e7df;border-radius:15px;padding:5px 7px;box-shadow:0 5px 18px #2f4d2d07;overflow:hidden;}
[data-testid="stDataFrame"],[data-testid="stExpander"]{background:#fff!important;border:1px solid #e2e7df;border-radius:12px;overflow:hidden;}
[data-testid="stVerticalBlockBorderWrapper"]{border-color:#e2e7df!important;border-radius:15px!important;background:#fff;}
.stButton > button,.stDownloadButton > button{background:#347362!important;border:1px solid #347362!important;border-radius:9px;color:white!important;min-height:42px;transition:transform .17s,background .17s;}.stButton > button p,.stDownloadButton > button p{color:#fff!important;font-weight:630;}.stButton > button:hover,.stDownloadButton > button:hover{background:#245948!important;transform:translateY(-1px);}
section[data-testid="stSidebar"] .stButton > button{background:#fff!important;border-color:#dce5da!important;}.stButton > button:focus-visible,.stDownloadButton > button:focus-visible{outline:2px solid #b87747;outline-offset:2px;}
section[data-testid="stSidebar"] .stButton > button p{color:#326352!important;}
@keyframes rise{from{opacity:0;transform:translateY(7px)}to{opacity:1;transform:translateY(0)}}
@media(max-width:900px){.block-container{padding:2.1rem 1rem 2rem;}.kpi-grid{gap:9px;}.kpi-card{padding:12px;}.period-chip{display:none;}}
@media(max-width:620px){.kpi-grid{grid-template-columns:1fr;}.kpi-card{min-height:0;}.page-title{font-size:27px;}.kpi-value{margin:7px 0 2px;}.kpi-foot{margin-top:4px;}}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important;}}
</style>""", unsafe_allow_html=True)
logo_col, brand_col = st.sidebar.columns([1, 3], gap="small")
with logo_col:
    if Path("logo_simalungun.png").is_file():
        st.image("logo_simalungun.png", width=56)
with brand_col:
    st.markdown('<div class="brand">Simalungun<br>Statistik Pertanian</div><div class="brand-sub">Portal analitik hortikultura</div>', unsafe_allow_html=True)
st.sidebar.divider()
st.sidebar.markdown('<div class="side-section">RUANG ANALISIS</div>', unsafe_allow_html=True)
PAGES = {"Ringkasan dashboard":"⌂   Ringkasan dashboard", "Produksi cabai":"▥   Produksi cabai", "Tren dan insight":"↗   Tren dan insight", "Kontribusi komoditas":"◉   Kontribusi komoditas", "Luas panen & produktivitas":"▧   Luas panen & produktivitas", "Data & metodologi":"≡   Data & metodologi", "Unduh laporan":"↓   Unduh laporan"}
page = st.sidebar.radio("Navigasi", list(PAGES), format_func=lambda name: PAGES[name], label_visibility="collapsed", key="nav_page")
st.sidebar.divider()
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
    st.caption("Periksa konfigurasi koneksi database atau coba muat ulang aplikasi.")
    st.stop()
# =========================================
# FILTER DATA
# =========================================

st.sidebar.markdown('<div class="side-section">FILTER DATA</div>', unsafe_allow_html=True)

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

def format_id(value, decimals=0):
    if pd.isna(value):
        return "—"
    return f"{value:,.{decimals}f}".replace(",", "_").replace(".", ",").replace("_", ".")

DESCRIPTIONS = {"Ringkasan dashboard":"Ikhtisar produksi, luas panen, dan hasil per hektare.", "Produksi cabai":"Bandingkan produksi menurut bulan, tahun, dan jenis komoditas.", "Tren dan insight":"Temuan deskriptif dan perubahan antarperiode.", "Kontribusi komoditas":"Komposisi produksi berdasarkan jenis cabai.", "Luas panen & produktivitas":"Analisis luas panen serta produksi per hektare.", "Data & metodologi":"Jelajahi data dan pahami sumber serta metode pengolahan.", "Unduh laporan":"Ekspor hasil analisis sesuai filter aktif."}
selected_years = ", ".join(map(str, sorted(tahun)))
st.markdown(f'<div class="page-top"><div><div class="crumb">Statistik pertanian &nbsp; / &nbsp; <strong>{html.escape(page)}</strong></div><div class="page-title">{html.escape(page)}</div><div class="page-sub">{html.escape(DESCRIPTIONS[page])}</div></div><div class="period-chip">Filter aktif<b>{html.escape(selected_years)} · {len(komoditas)} komoditas</b></div></div>',unsafe_allow_html=True)

ICONS={"production":'<path d="M3 17l6-6 4 4 8-9M15 6h6v6"/>',"land":'<path d="M3 7l9-4 9 4-9 4-9-4zM3 12l9 4 9-4M3 17l9 4 9-4"/>',"yield":'<path d="M4 19V5M4 19h16M8 15v-4M12 15V8M16 15v-6M20 15V5"/>'}
def sparkline(series, color):
    values=[float(x) for x in series if pd.notna(x) and math.isfinite(float(x))]
    if len(values)<2: return ""
    lo,hi=min(values),max(values)
    coords=" ".join(f"{2+i*73/(len(values)-1):.1f},{23-(v-lo)*19/(hi-lo if hi!=lo else 1):.1f}" for i,v in enumerate(values))
    return f'<svg class="sparkline" viewBox="0 0 77 27" aria-hidden="true"><polyline points="{coords}" fill="none" stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'

def show_kpis():
    yearly=data.groupby("tahun",sort=True)[["produksi_ton","luas_panen_ha"]].sum()
    specs=[("red","production","Total produksi",total_produksi,"ton",0,"Akumulasi produksi",yearly.produksi_ton,"#b75242"),("green","land","Total luas panen",total_luas,"ha",0,"Akumulasi luas panen",yearly.luas_panen_ha,"#32715c"),("gold","yield","Produktivitas tertimbang",produktivitas,"ton/ha",2,"Produksi ÷ luas panen",yearly.produksi_ton/yearly.luas_panen_ha.where(yearly.luas_panen_ha>0),"#9d7637")]
    cards=[]
    for kind,ic,label,val,unit,dec,note,series,color in specs:
        cards.append(f'<div class="kpi-card {kind}"><div class="kpi-top"><span class="kpi-icon"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICONS[ic]}</svg></span><span class="kpi-label">{label}</span></div><div class="kpi-value">{format_id(val,dec)} <span class="kpi-unit">{unit}</span></div><div class="kpi-foot"><span class="kpi-note">{note}</span>{sparkline(series,color)}</div></div>')
    st.markdown('<div class="kpi-grid">'+''.join(cards)+'</div>',unsafe_allow_html=True)

def show_hero():
    st.components.v1.html(r"""<!doctype html><html lang="id"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><style>
*{box-sizing:border-box}body{margin:0;font-family:Inter,"Segoe UI",system-ui,sans-serif}.banner{height:186px;position:relative;overflow:hidden;border-radius:18px;background:radial-gradient(ellipse at 80% 50%,#648975 0%,transparent 49%),linear-gradient(110deg,#223d33,#365e4c 80%);color:#fff;display:flex;align-items:center;padding:23px 28px;isolation:isolate}.copy{position:relative;z-index:2;width:70%;animation:enter .5s ease both}.kicker{font-size:10px;font-weight:700;letter-spacing:1.8px;color:#d4e0c9}.kicker:before{content:'●';color:#edc58b;margin-right:8px}h1{font-size:clamp(23px,3.4vw,34px);font-weight:680;letter-spacing:-1.3px;line-height:1.14;margin:10px 0 6px}p{font-size:12px;color:#dce9dc;line-height:1.55;margin:0;max-width:440px}.meta{display:inline-block;margin-top:11px;color:#e7e9d5;font-size:10px;letter-spacing:.5px}.art{position:absolute;width:41%;height:100%;right:0;top:0;overflow:hidden;z-index:0}.pepper1{transform-origin:50% 50%;animation:float 5.5s ease-in-out infinite}.pepper2{transform-origin:50% 50%;animation:float 6.3s ease-in-out infinite reverse}.leaves{animation:sway 7s ease-in-out infinite;transform-origin:80% 80%}@keyframes float{50%{transform:translateY(-7px) rotate(2deg)}}@keyframes sway{50%{transform:rotate(2deg)}}@keyframes enter{from{opacity:0;transform:translateY(7px)}to{opacity:1;transform:translateY(0)}}@media(max-width:500px){.banner{padding:18px;}.copy{width:93%}.art{opacity:.26;width:60%}h1{font-size:24px}}@media(prefers-reduced-motion:reduce){*{animation:none!important}}
</style></head><body><section class="banner"><div class="copy"><div class="kicker">DATA HORTIKULTURA · SIMALUNGUN</div><h1>Produksi cabai Kabupaten Simalungun</h1><p>Pusat informasi produksi, luas panen, dan produktivitas untuk analisis pertanian daerah.</p><span class="meta">BPS / SPH-SBS &nbsp; • &nbsp; Periode 2021–2025</span></div><svg class="art" viewBox="0 0 420 200" preserveAspectRatio="xMidYMid slice" aria-hidden="true"><defs><linearGradient id="chili" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#f3a174"/><stop offset=".45" stop-color="#ce5542"/><stop offset="1" stop-color="#92392e"/></linearGradient><linearGradient id="gold" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#f1be72"/><stop offset="1" stop-color="#ba6436"/></linearGradient><linearGradient id="leaf"><stop stop-color="#b0c898"/><stop offset="1" stop-color="#57866a"/></linearGradient></defs><g fill="none" stroke="#d7ead2" opacity=".18"><circle cx="290" cy="100" r="91"/><circle cx="290" cy="100" r="120"/><circle cx="290" cy="100" r="148"/><path d="M0 167Q100 104 201 157T420 142M0 184Q100 119 201 172T420 155"/></g><g class="leaves" fill="url(#leaf)" opacity=".8"><path d="M267 91Q197 92 185 37Q242 36 267 91Z"/><path d="M281 79Q271 20 322 5Q332 59 281 79Z"/><path d="M305 107Q351 58 405 77Q374 126 305 107Z"/><path d="M262 128Q204 159 174 120Q213 97 262 128Z"/></g><g fill="none" stroke="#c8e0bc" stroke-width="1.3" opacity=".65"><path d="M185 37L267 91M322 5L281 79M405 77L305 107M174 120L262 128"/></g><g class="pepper1"><path d="M289 55Q315 44 328 71C346 104 321 144 290 165Q264 182 227 180Q217 178 231 174C270 161 279 125 274 94Q270 66 289 55Z" fill="url(#chili)"/><path d="M286 78Q298 133 250 167" fill="none" stroke="#ffb28d" stroke-width="4" stroke-linecap="round" opacity=".45"/><path d="M277 64Q289 44 312 53L322 69Q305 64 289 75Z" fill="#83a76c"/><path d="M300 55Q298 38 313 24" fill="none" stroke="#b5cb90" stroke-width="8" stroke-linecap="round"/></g><g class="pepper2"><path d="M347 104Q371 95 376 121Q387 159 344 185Q326 195 303 194Q336 179 343 148Q334 117 347 104Z" fill="url(#gold)"/><path d="M344 111Q351 98 368 106L373 114Q360 109 350 119Z" fill="#8ca873"/><path d="M359 108Q360 94 369 88" stroke="#b1c68d" stroke-width="5" fill="none" stroke-linecap="round"/></g></svg></section></body></html>""",height=190,scrolling=False)

def monthly():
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

        color_discrete_map={"2021": "#337365", "2022": "#ba5847", "2023": "#b48a47", "2024": "#527b99", "2025": "#82769c"},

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

        height=360,

        autosize=True,

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="#FFFFFF",

        font=dict(
            family="Inter, Segoe UI, Inter, Segoe UI, sans-serif",
            size=12,
            color="#40524a"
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
            linecolor="#dce4dd"
        ),

        yaxis=dict(
            title="Produksi (Ton)",
            rangemode="tozero",
            gridcolor="#edf0eb",
            zeroline=False,
            tickformat=",.0f"
        )
    )

    # TAMPILKAN GRAFIK
    st.plotly_chart(
        fig1,
            theme=None,
        use_container_width=True,
        config={
        
            "displaylogo": False,
            "responsive": True
        }
    )

    # GRAFIK PRODUKSI TAHUNAN

def annual():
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
            "2021": "#337365",
            "2022": "#ba5847",
            "2023": "#b48a47",
            "2024": "#527b99",
            "2025": "#82769c"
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

        height=360,

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="#FFFFFF",

        font=dict(
            family="Inter, Segoe UI, Inter, Segoe UI, sans-serif",
            size=12,
            color="#40524a"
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
            linecolor="#dce4dd"
        ),

        yaxis=dict(
            title="Produksi (Ton)",
            rangemode="tozero",
            gridcolor="#edf0eb",
            zeroline=False,
            tickformat=",.0f"
        )
    )

    # TAMPILKAN GRAFIK
    st.plotly_chart(
        fig2,
            theme=None,
        use_container_width=True,
        config={
        
            "displaylogo": False,
            "responsive": True
        }
    )

def commodity():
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
            "Cabai Besar": "#ba5847",
            "Cabai Keriting": "#b48a47",
            "Cabai Rawit": "#337365"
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

        height=360,

        autosize=True,

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="#FFFFFF",

        font=dict(
            family="Inter, Segoe UI, Inter, Segoe UI, sans-serif",
            size=12,
            color="#40524a"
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
            linecolor="#dce4dd"
        ),

        yaxis=dict(
            title="Produksi (Ton)",
            rangemode="tozero",
            gridcolor="#edf0eb",
            zeroline=False,
            tickformat=",.0f"
        )
    )

    # TAMPILKAN GRAFIK
    st.plotly_chart(
        fig3,
            theme=None,
        use_container_width=True,
        config={
        
            "displaylogo": False,
            "responsive": True
        }
    )

def area():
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

        color_discrete_map={"2021": "#337365", "2022": "#ba5847", "2023": "#b48a47", "2024": "#527b99", "2025": "#82769c"},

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

        height=360,

        autosize=True,

        paper_bgcolor="rgba(0,0,0,0)",

        plot_bgcolor="#FFFFFF",

        font=dict(
            family="Inter, Segoe UI, Inter, Segoe UI, sans-serif",
            size=12,
            color="#40524a"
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
            linecolor="#dce4dd"
        ),

        yaxis=dict(
            title="Luas Panen (Ha)",
            rangemode="tozero",
            gridcolor="#edf0eb",
            zeroline=False,
            tickformat=",.0f"
        )
    )

    # TAMPILKAN GRAFIK
    st.plotly_chart(
        fig4,
            theme=None,
        use_container_width=True,
        config={
        
            "displaylogo": False,
            "responsive": True
        }
    )

def table_data():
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

def automatic():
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

def trend():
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
                            "Menurun": "#ba5847",
                            "Stabil": "#b48a47"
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

                        height=360,

                        paper_bgcolor="rgba(0,0,0,0)",
                        plot_bgcolor="#FFFFFF",

                        font=dict(
                            family="Inter, Segoe UI, Inter, Segoe UI, sans-serif",
                            size=12,
                            color="#40524a"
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
                        gridcolor="#edf0eb"
                    )

                    # SUMBU Y
                    fig_tren.update_yaxes(
                        title="Komoditas",
                        showgrid=False
                    )

                    # TAMPILKAN GRAFIK
                    st.plotly_chart(
                        fig_tren,
            theme=None,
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
                    "Cabai Besar": "#ba5847",
                    "Cabai Keriting": "#b48a47",
                    "Cabai Rawit": "#337365"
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

                height=360,

                autosize=True,

                paper_bgcolor="rgba(0,0,0,0)",

                plot_bgcolor="#FFFFFF",

                font=dict(
                    family="Inter, Segoe UI, Inter, Segoe UI, sans-serif",
                    size=12,
                    color="#40524a"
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

                gridcolor="#edf0eb",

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
            theme=None,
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

def contribution():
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
                    "Cabai Besar": "#ba5847",
                    "Cabai Keriting": "#b48a47",
                    "Cabai Rawit": "#337365"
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

                height=360,

                paper_bgcolor="rgba(0,0,0,0)",

                plot_bgcolor="#FFFFFF",

                font=dict(
                    family="Inter, Segoe UI, Inter, Segoe UI, sans-serif",
                    size=12,
                    color="#40524a"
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
                            color="#26392e"
                        )
                    )
                ]
            )

            # TAMPILKAN GRAFIK
            st.plotly_chart(
                fig_kontribusi,
            theme=None,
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

def productivity_page():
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
                    "Cabai Besar": "#ba5847",
                    "Cabai Keriting": "#b48a47",
                    "Cabai Rawit": "#337365"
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

                height=360,

                autosize=True,

                paper_bgcolor="rgba(0,0,0,0)",

                plot_bgcolor="#FFFFFF",

                font=dict(
                    family="Inter, Segoe UI, Inter, Segoe UI, sans-serif",
                    size=12,
                    color="#40524a"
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
                linecolor="#dce4dd"
            )

            # SUMBU Y
            fig_lahan.update_yaxes(
                title="Produktivitas (Ton/Ha)",
                rangemode="tozero",
                gridcolor="#edf0eb",
                zeroline=False,
                tickformat=".2f"
            )

            # TAMPILKAN GRAFIK
            st.plotly_chart(
                fig_lahan,
            theme=None,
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
                        "Cabai Besar": "#ba5847",
                        "Cabai Keriting": "#b48a47",
                        "Cabai Rawit": "#337365"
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

                    height=360,

                    paper_bgcolor="rgba(0,0,0,0)",
                    plot_bgcolor="#FFFFFF",

                    font=dict(
                        family="Inter, Segoe UI, Inter, Segoe UI, sans-serif",
                        size=12,
                        color="#40524a"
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
                        linecolor="#dce4dd"
                    ),

                    yaxis=dict(
                        title="Produktivitas (Ton/Ha)",
                        rangemode="tozero",
                        gridcolor="#edf0eb",
                        zeroline=False,
                        tickformat=".2f"
                    )
                )

                st.plotly_chart(
                    fig_tahunan_lahan,
            theme=None,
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

def export_reports():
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

if page == "Ringkasan dashboard":
    show_hero()
    show_kpis()
    left, right = st.columns([1.55, 1], gap="medium")
    with left:
        st.subheader("Tren produksi bulanan")
        monthly()
    with right:
        st.subheader("Produksi tahunan")
        annual()
    st.caption("Grafik mengikuti filter tahun dan komoditas. Garis kecil pada kartu menunjukkan ringkasan tahunan dalam periode terpilih.")
    with st.expander("Ringkasan temuan statistik", expanded=False):
        automatic()
elif page == "Produksi cabai":
    show_kpis()
    st.subheader("Tren produksi bulanan")
    monthly()
    a,b=st.columns(2,gap="medium")
    with a:
        st.subheader("Perbandingan tahunan")
        annual()
    with b:
        st.subheader("Produksi berdasarkan komoditas")
        commodity()
elif page == "Tren dan insight":
    automatic()
    st.divider()
    trend()
elif page == "Kontribusi komoditas":
    contribution()
elif page == "Luas panen & produktivitas":
    st.subheader("Perkembangan luas panen")
    area()
    productivity_page()
elif page == "Data & metodologi":
    table_data()
elif page == "Unduh laporan":
    export_reports()

if st.sidebar.button("↻  Muat ulang data", use_container_width=True):
    st.cache_data.clear()
    st.rerun()
st.sidebar.caption("Sumber: BPS Kabupaten Simalungun / SPH-SBS. Data historis, bukan pemantauan langsung.")
st.markdown('<div style="margin-top:22px;padding:14px 0;border-top:1px solid #dce4db;color:#64756a;font-size:11px;">Statistik Pertanian Simalungun &nbsp;·&nbsp; BPS / SPH-SBS &nbsp;·&nbsp; Data historis 2021–2025</div>',unsafe_allow_html=True)

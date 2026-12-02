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
st.markdown(
    """
        <style>

    /* =========================================
       1. BACKGROUND UTAMA
    ========================================= */

    :root {
        color-scheme: light;
    }

   



.stApp {
    background: #DCE5D9 !important;
    color: #24352D !important;
}


[data-testid="stAppViewContainer"] {
    background: transparent !important;
}

[data-testid="stHeader"] {
    background: transparent !important;
}



/* =========================================
   2. WARNA TEKS UTAMA - CHILI PREMIUM
========================================= */

.main,
.main p,
.main li,
.main label,
.main [data-testid="stMarkdownContainer"],
.main [data-testid="stCaptionContainer"] {
    color: #24352D !important;
}

.main h1 {
    color: #18352D !important;
    font-weight: 800 !important;
    letter-spacing: -0.8px;
}

.main h2,
.main h3 {
    color: #365747 !important;
    font-weight: 800 !important;
}

.main strong,
.main b {
    color: #18352D !important;
}

.main a {
    color: #B94B40 !important;
}

 
/* =========================================
   3. SIDEBAR - CHILI MAROON
========================================= */

section[data-testid="stSidebar"] {
    background: linear-gradient(
        180deg,
        #18352D 0%,
        #365747 100%
    ) !important;

    border-right: 1px solid #18352D;
}

section[data-testid="stSidebar"] > div {
    background: transparent !important;
    padding-top: 1.5rem;
}

section[data-testid="stSidebar"] h1,
section[data-testid="stSidebar"] h2,
section[data-testid="stSidebar"] h3,
section[data-testid="stSidebar"] p {
    color: #FFFFFF !important;
}

section[data-testid="stSidebar"]
[data-testid="stCaptionContainer"] {
    color: #DBE8DB !important;
}

section[data-testid="stSidebar"]
[data-testid="stWidgetLabel"] p {
    color: #FFFFFF !important;
    font-weight: 700;
}

section[data-testid="stSidebar"]
[data-baseweb="select"] > div {
    background: #FFFFFF !important;
    border: 1px solid #C6D7C8 !important;
    border-radius: 9px;
}

section[data-testid="stSidebar"]
[data-baseweb="select"] input {
    color: #24352D !important;
}

section[data-testid="stSidebar"]
[data-baseweb="tag"] {
    background: #E4EDE1 !important;
}

section[data-testid="stSidebar"]
[data-baseweb="tag"] span {
    color: #365747 !important;
}

section[data-testid="stSidebar"]
.stButton > button {
    background: #FFFFFF !important;
    color: #365747 !important;
    border: 1px solid #C6D7C8;
    font-weight: 700;
}


/* =========================================
   4. KARTU STATISTIK - CHILI PREMIUM
========================================= */

[data-testid="stMetric"] {
    background: #FFFFFF !important;

    border: 1px solid #C4D2C2 !important;
    border-left: 5px solid #B94B40 !important;

    border-radius: 18px !important;
    padding: 24px 22px !important;
    min-height: 145px;

    box-shadow: 0 6px 20px
        rgba(100, 25, 25, 0.08) !important;

    transition: all 0.25s ease;
}

[data-testid="stMetric"]:hover {
    transform: translateY(-4px);
    border-color: #77927D !important;

    box-shadow: 0 12px 26px
        rgba(100, 25, 25, 0.13) !important;
}

[data-testid="stMetricLabel"] {
    color: #43594A !important;
    font-size: 13px !important;
    font-weight: 750 !important;
    letter-spacing: 0.4px;
}

[data-testid="stMetricValue"] {
    color: #365747 !important;
    font-size: 30px !important;
    font-weight: 850 !important;
    letter-spacing: -0.5px;
}

[data-testid="stMetricDelta"] {
    font-weight: 700 !important;
}
    /* =========================================
       5. TOMBOL
    ========================================= */


.stButton > button,
.stDownloadButton > button {
    background: #365747 !important;
    color: #FFFFFF !important;

    border-radius: 11px;
    border: 1px solid #365747;
    font-weight: 700;
    min-height: 43px;

    transition: all 0.2s ease;
}

.stButton > button:hover,
.stDownloadButton > button:hover {
    background: #B94B40 !important;
    border-color: #B94B40 !important;
    color: #FFFFFF !important;
}
    
/* =========================================
   6. TAB NAVIGASI - NAVY CORPORATE
========================================= */

.stTabs [data-baseweb="tab-list"] {
    gap: 8px;
    border-bottom: 1px solid #C4D2C2;
}

.stTabs [data-baseweb="tab"] {
    background: #E5EBE1;
    color: #18352D !important;
    border-radius: 10px 10px 0 0;
    padding: 11px 17px;
    font-weight: 700;
}

.stTabs [aria-selected="true"] {
    background: #365747 !important;
    color: #FFFFFF !important;
}

.stTabs [aria-selected="true"] * {
    color: #FFFFFF !important;
}

/* 7. KARTU GRAFIK */

div[data-testid="stPlotlyChart"] {
    background: #FFFFFF !important;
    border: 1px solid #C4D2C2;
    border-radius: 17px;
    padding: 12px;
    box-shadow: 0 4px 15px
        rgba(80, 30, 30, 0.06);
}

/* 8. TABEL DATA */

div[data-testid="stDataFrame"] {
    background: #FFFFFF !important;
    border: 1px solid #C4D2C2;
    border-radius: 13px;
    overflow: hidden;
}

/* 9. EXPANDER */

div[data-testid="stExpander"] {
    background: #FFFFFF !important;
    border: 1px solid #C4D2C2;
    border-radius: 13px;
}

/* 10. PEMBATAS */

hr {
    border-color: #A9BBAA;
    margin-top: 1.5rem;
    margin-bottom: 1.5rem;
}
    /* =========================================
       11. RESPONSIVE MOBILE
    ========================================= */

    @media screen and (max-width: 768px) {

        .block-container {
            padding-left: 1rem;
            padding-right: 1rem;
            padding-top: 1rem;
        }

        [data-testid="stMetric"] {
            padding: 12px;
        }

        [data-testid="stMetricValue"] {
            font-size: 1.3rem !important;
        }

        .main h1 {
            font-size: 1.7rem !important;
        }

        .main h2 {
            font-size: 1.35rem !important;
        }
    }

/* SIDEBAR MENU - FORCE LIGHT TEXT */

section[data-testid="stSidebar"]
[data-testid="stMarkdownContainer"] a,
section[data-testid="stSidebar"]
[data-testid="stMarkdownContainer"] a:link,
section[data-testid="stSidebar"]
[data-testid="stMarkdownContainer"] a:visited {

    color: #FFFFFF !important;

    text-decoration: none !important;

    background: rgba(255,255,255,0.09) !important;

    border: 1px solid rgba(255,255,255,0.13) !important;

    border-radius: 10px !important;

    display: block !important;

    padding: 11px 13px !important;

    margin: 7px 0 !important;

    font-weight: 600 !important;
}

section[data-testid="stSidebar"]
[data-testid="stMarkdownContainer"] a:hover {

    color: #FFFFFF !important;

    background: rgba(255,255,255,0.22) !important;

    border-color: rgba(255,255,255,0.35) !important;

    text-decoration: none !important;
}
/* =====================================
   FIX TULISAN TOMBOL SIDEBAR
===================================== */

section[data-testid="stSidebar"] .stButton > button {
    background: #FFFFFF !important;
    color: #18352D !important;
    border: 1px solid #C6D7C8 !important;
    font-weight: 800 !important;
}

section[data-testid="stSidebar"] .stButton > button p,
section[data-testid="stSidebar"] .stButton > button span {
    color: #18352D !important;
}

/* Executive dashboard: refined surfaces and restrained motion */
.stApp {background:#DCE5D9 !important;}
.block-container {max-width:1440px; padding-top:2.1rem; padding-bottom:3rem;}
section[data-testid="stSidebar"] {background:linear-gradient(165deg,#142D26,#213E33 70%,#365747) !important;}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] a {font-size:13px; transition:background .2s,transform .2s;}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] a:hover {transform:translateX(3px);}
.ag-hero {position:relative; isolation:isolate; overflow:hidden; display:flex; align-items:center; justify-content:space-between; gap:24px; min-height:292px; padding:36px 42px; border-radius:22px; background:linear-gradient(115deg,#18352D 0%,#294B3C 62%,#486B51 100%); box-shadow:0 12px 30px #18352D20; animation:ag-enter .65s ease both;}
.ag-hero:before {content:''; position:absolute; inset:0; z-index:-1; background:radial-gradient(ellipse at 85% 22%,#ffffff17,transparent 55%);}
.ag-copy {flex:1; min-width:0; z-index:2;}
.ag-kicker {display:flex; align-items:center; gap:9px; color:#E9D7B1; font-size:11px; font-weight:750; letter-spacing:1.8px;}
.ag-kicker span {width:7px;height:7px;border-radius:50%;background:#c4dca1;box-shadow:0 0 0 4px #c4dca126;}
.ag-hero h1 {color:#fff !important; font-size:clamp(28px,3.1vw,48px) !important; font-weight:800 !important; line-height:1.1; margin:17px 0 8px; letter-spacing:-1.5px; padding:0;}
.ag-hero h2 {color:#E0EDDC !important; font-size:clamp(18px,2vw,24px) !important; font-weight:500 !important; margin:0; padding:0;}
.ag-hero p {color:#E3ECE1 !important; font-size:14px; line-height:1.65; max-width:530px; margin:16px 0 20px;}
.ag-period {display:inline-flex;align-items:center;gap:13px;border:1px solid #ffffff38;background:#ffffff12;border-radius:8px;padding:9px 12px;color:#E9E7D4;font-size:10px;letter-spacing:1px;}
.ag-period strong {color:white !important;font-size:13px;letter-spacing:.2px;}
.ag-art {position:relative; width:250px; height:230px; flex:none;display:grid;place-items:center;}
.ag-glass {width:178px;height:178px;border-radius:35px;background:linear-gradient(145deg,#ffffff25,#ffffff08);border:1px solid #ffffff38;box-shadow:0 20px 35px #122C2438,inset 0 1px 0 #ffffff25;display:grid;place-items:center;transform:rotate(-7deg);}
.ag-pepper {width:162px;height:162px;overflow:visible;filter:drop-shadow(0 13px 9px #122C2455);animation:ag-float 4.8s ease-in-out infinite;}
.ag-orbit {position:absolute;width:242px;height:242px;border:1px solid #ffffff20;border-radius:50%;}
.ag-orbit-2 {width:310px;height:310px;border-style:dashed;animation:ag-spin 45s linear infinite;}
.ag-dot {position:absolute;width:7px;height:7px;border-radius:50%;background:#d5e5aa;box-shadow:0 0 15px #d5e5aa;animation:ag-pulse 3s ease-in-out infinite;}
.ag-dot-one {top:22px;right:40px;}.ag-dot-two {bottom:36px;left:14px;animation-delay:1.4s;}
.ag-art-label {position:absolute;bottom:-2px;color:#E5E8D5;font-size:9px;letter-spacing:2px;}
[data-testid="stMetric"] {border:1px solid #C4D2C2 !important;border-left:3px solid #B94B40 !important;border-radius:14px !important;padding:19px 18px !important;min-height:125px;box-shadow:0 4px 15px #25352a09 !important;animation:ag-enter .55s ease both;}
[data-testid="stMetricValue"] {color:#24352D !important;font-size:clamp(19px,2.25vw,29px) !important;}
[data-testid="stPlotlyChart"] {border:1px solid #C4D2C2 !important;border-radius:14px !important;box-shadow:0 4px 15px #25352a08 !important;transition:box-shadow .25s;}
[data-testid="stPlotlyChart"]:hover {box-shadow:0 8px 24px #25352a12 !important;}
[data-testid="stHeading"] h2 {font-size:1.45rem;letter-spacing:-.45px;color:#24352D !important;}
@keyframes ag-enter {from{opacity:0;transform:translateY(12px)}to{opacity:1;transform:translateY(0)}}
@keyframes ag-float {0%,100%{transform:translateY(0) rotate(5deg)}50%{transform:translateY(-10px) rotate(10deg)}}
@keyframes ag-spin {to{transform:rotate(360deg)}}
@keyframes ag-pulse {0%,100%{opacity:.45}50%{opacity:1}}
@media(max-width:720px){.ag-hero{padding:25px;min-height:0;gap:12px}.ag-art{width:120px;height:145px}.ag-glass{width:105px;height:105px;border-radius:22px}.ag-pepper{width:97px;height:97px}.ag-orbit{width:140px;height:140px}.ag-orbit-2{width:180px;height:180px}.ag-art-label{display:none}.ag-kicker{font-size:9px;letter-spacing:.8px}}
@media(max-width:460px){.ag-hero{flex-direction:column;align-items:flex-start}.ag-art{align-self:center;height:120px}.ag-hero h1{font-size:28px !important}}
@media(prefers-reduced-motion:reduce){.ag-hero,.ag-pepper,.ag-orbit,.ag-dot,[data-testid="stMetric"]{animation:none !important;transition:none !important;}}

    

/* Botanical Executive: coherent surfaces, readable text, subtle botanical atmosphere. */
:root {color-scheme:light; --ag-ink:#24352D; --ag-muted:#3C5145; --ag-surface:#FAF9F3; --ag-edge:#B9CABA; --ag-primary:#365747; --ag-accent:#B94B40;}
.stApp {background-color:#DCE5D9 !important; background-image:radial-gradient(ellipse at 100% 0%,#C2D3C0 0%,transparent 48%),radial-gradient(ellipse at 0% 100%,#CBDAC9 0%,transparent 52%),linear-gradient(135deg,#D5E0D2 0%,#E7EDE2 52%,#D5E2D4 100%) !important;background-attachment:fixed !important;color:var(--ag-ink) !important;}
[data-testid="stAppViewContainer"], [data-testid="stMain"], .main,[data-testid="stMainBlockContainer"], [data-testid="stHeader"] {background:transparent !important;}
[data-testid="stMain"] h1,[data-testid="stMain"] h2,[data-testid="stMain"] h3,[data-testid="stMain"] h4,.main h2,.main h3 {color:#18352D !important;letter-spacing:-.035em;}
[data-testid="stMain"] [data-testid="stMarkdownContainer"], [data-testid="stMain"] [data-testid="stMarkdownContainer"] p,[data-testid="stMain"] [data-testid="stMarkdownContainer"] li, .main p,.main li {color:#24352D !important;}
[data-testid="stMain"] [data-testid="stMarkdownContainer"] strong,[data-testid="stMain"] [data-testid="stMarkdownContainer"] b,.main strong {color:#18352D !important;}
.stApp [data-testid="stCaptionContainer"], .stApp [data-testid="stCaptionContainer"] * {color:#3C5145 !important;opacity:1 !important;-webkit-text-fill-color:#3C5145 !important;}
.stApp [data-testid="stCaptionContainer"] p {font-size:.94rem !important;font-weight:500 !important;line-height:1.65 !important;}
.stApp [data-testid="stSidebar"] [data-testid="stCaptionContainer"],.stApp [data-testid="stSidebar"] [data-testid="stCaptionContainer"] * {color:#E0EADD !important;-webkit-text-fill-color:#E0EADD !important;}
section[data-testid="stSidebar"] {background:linear-gradient(155deg,#142D26 0%,#213E33 65%,#365747 100%) !important;border-right:1px solid #365747 !important;}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] a {background:#FFFFFF0D !important;border:1px solid #FFFFFF19 !important;color:#F4F7EF !important;box-shadow:none !important;}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] a:hover,section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] a:focus-visible {background:#FFFFFF22 !important;border-color:#C4A36D !important;}
section[data-testid="stSidebar"] [data-baseweb="select"] > div {background:#F3F6EE !important;color:#24352D !important;border:1px solid #B9CABA !important;}
section[data-testid="stSidebar"] [data-baseweb="tag"] {background:#DCE8D9 !important;}
section[data-testid="stSidebar"] [data-baseweb="tag"] span {color:#18352D !important;}
section[data-testid="stSidebar"] [data-baseweb="select"] svg {color:#365747 !important;}
.ag-hero {background:linear-gradient(115deg,#18352D 0%,#294B3C 56%,#486B51 100%) !important;box-shadow:0 14px 32px #18352D26 !important;border:1px solid #577961;}
.ag-hero:before {background:radial-gradient(ellipse at 85% 22%,#C4A36D35,transparent 52%),radial-gradient(ellipse at 20% 120%,#77927D33,transparent 60%);}
.stApp .ag-hero h1,.stApp [data-testid="stMain"] .ag-hero h1 {color:#FFFDF5 !important;}
.stApp .ag-hero h2,.stApp [data-testid="stMain"] .ag-hero h2 {color:#E0EDDC !important;}
.stApp .ag-hero p,.stApp [data-testid="stMain"] [data-testid="stMarkdownContainer"] .ag-hero p {color:#E3ECE1 !important;}
.stApp .ag-hero .ag-period strong,.stApp [data-testid="stMain"] [data-testid="stMarkdownContainer"] .ag-period strong {color:#FFFDF5 !important;}
.ag-glass {background:linear-gradient(145deg,#E4EBCB26,#FFFFFF08);border:1px solid #D5E5C74D;}
.ag-dot {background:#E2C78F;box-shadow:0 0 15px #E2C78F;}
[data-testid="stMain"] [data-testid="stMetric"],.main [data-testid="stMetric"] {background:linear-gradient(155deg,#FFFEF8,#F1F5EB) !important;border:1px solid var(--ag-edge) !important;border-left:3px solid #365747 !important;box-shadow:0 5px 16px #18352D0D !important;}
[data-testid="stMain"] [data-testid="stMetric"]:hover {border-color:#77927D !important;box-shadow:0 9px 23px #18352D20 !important;}
.stApp [data-testid="stMetricLabel"],.stApp [data-testid="stMetricLabel"] p {color:#3C5145 !important;font-weight:600 !important;opacity:1 !important;}
.stApp [data-testid="stMetricValue"] {color:#18352D !important;}
[data-testid="stPlotlyChart"],[data-testid="stDataFrame"],[data-testid="stExpander"],[data-testid="stVerticalBlockBorderWrapper"] > div {border-color:var(--ag-edge) !important;}
[data-testid="stPlotlyChart"],[data-testid="stExpander"],[data-testid="stDataFrame"] {background:#FAF9F3 !important;box-shadow:0 5px 18px #18352D0D !important;}
.stApp [data-testid="stExpander"] summary p {color:#24352D !important;font-weight:600 !important;}
[data-testid="stMain"] hr,.main hr {border-color:#B5C5B5 !important;margin-top:1rem;margin-bottom:1rem;}
.stButton > button,.stDownloadButton > button {background:#365747 !important;border-color:#365747 !important;color:#FFFFFF !important;}
.stButton > button:hover,.stDownloadButton > button:hover {background:#18352D !important;border-color:#18352D !important;}
.stApp [data-testid="stMain"] .stButton > button p,.stApp [data-testid="stMain"] .stDownloadButton > button p {color:#FFFFFF !important;}
section[data-testid="stSidebar"] .stButton > button {background:#E8EFE3 !important;color:#18352D !important;border-color:#C4D2C2 !important;}
section[data-testid="stSidebar"] .stButton > button p,section[data-testid="stSidebar"] .stButton > button span {color:#18352D !important;}
@media(prefers-reduced-motion:reduce){section[data-testid="stSidebar"] a,[data-testid="stMetric"],[data-testid="stPlotlyChart"]{transition:none !important;}}
</style>
    """,
    unsafe_allow_html=True
)

# =========================================
# MENU NAVIGASI DASHBOARD - STABIL
# =========================================


# =========================================
# IDENTITAS SIDEBAR - KABUPATEN SIMALUNGUN
# =========================================

logo_col, brand_col = st.sidebar.columns(
    [1, 3],
    gap="small"
)

with logo_col:
    st.image(
        "logo_simalungun.png",
        width=65
    )


with brand_col:
    st.markdown(
        '<div style="padding-top:5px;">'
        '<div style="font-size:16px;'
        'font-weight:850;'
        'color:#FFFFFF;'
        'line-height:1.3;">'
        'SIMALUNGUN<br>DASHBOARD'
        '</div>'
        '<div style="font-size:11px;'
        'color:#DBE8DB;'
        'margin-top:7px;'
        'line-height:1.4;">'
        'Pusat Informasi Produksi Cabai'
        '</div>'
        '</div>',
        unsafe_allow_html=True
    )

st.sidebar.markdown("---")

st.sidebar.markdown("**MENU UTAMA**")

st.sidebar.markdown(
    "[🏠 Ringkasan Dashboard](#ringkasan-dashboard)"
)

st.sidebar.markdown(
    "[📈 Tren Produksi Bulanan](#grafik-bulanan)"
)

st.sidebar.markdown(
    "[📊 Perbandingan Tahunan](#perbandingan-tahunan)"
)

st.sidebar.markdown(
    "[📉 Analisis Tren Komoditas](#analisis-tren-komoditas)"
)

st.sidebar.markdown(
    "[🥧 Kontribusi Komoditas](#kontribusi-komoditas)"
)

st.sidebar.markdown(
    "[🌱 Produktivitas dan Luas Panen](#produktivitas-lahan)"
)

st.sidebar.markdown(
    "[📋 Data Produksi Bulanan](#data-bulanan)"
)

st.sidebar.divider()

# =========================================
# HERO SECTION - PREMIUM DASHBOARD
# =========================================

st.markdown(
    """
<div class="ag-hero">
  <div class="ag-copy">
    <div class="ag-kicker"><span></span> PUSAT INFORMASI PERTANIAN</div>
    <h1>Dashboard Produksi Cabai</h1>
    <h2>Kabupaten Simalungun</h2>
    <p>Analisis produksi, luas panen, dan produktivitas cabai dalam satu dashboard interaktif.</p>
    <div class="ag-period">PERIODE DATA <strong>2021–2025</strong></div>
  </div>
  <div class="ag-art" aria-hidden="true">
    <div class="ag-orbit"></div><div class="ag-orbit ag-orbit-2"></div>
    <div class="ag-glass">
      <svg viewBox="0 0 220 220" xmlns="http://www.w3.org/2000/svg" class="ag-pepper">
        <defs>
          <linearGradient id="pepperRed" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#ff8266"/><stop offset=".4" stop-color="#ed4037"/><stop offset="1" stop-color="#8d101f"/></linearGradient>
          <linearGradient id="pepperGreen" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#b4d785"/><stop offset="1" stop-color="#38774a"/></linearGradient>
        </defs>
        <path d="M145 55 C177 61 183 90 164 126 C143 169 91 193 38 179 C27 176 28 171 42 168 C90 156 108 124 111 91 C113 68 126 55 145 55Z" fill="url(#pepperRed)" stroke="#ff8c78" stroke-opacity=".55" stroke-width="1.5"/>
        <path d="M126 74 C120 119 101 151 62 168" fill="none" stroke="#ffc0a5" stroke-width="6" stroke-linecap="round" opacity=".5"/>
        <path d="M119 67 C113 51 129 43 144 47 C151 39 168 45 171 56 C180 62 176 76 164 76 C151 69 141 83 130 73Z" fill="url(#pepperGreen)"/>
        <path d="M145 51 C144 37 151 24 164 20" fill="none" stroke="#a8cd76" stroke-width="10" stroke-linecap="round"/>
      </svg>
    </div>
    <div class="ag-dot ag-dot-one"></div><div class="ag-dot ag-dot-two"></div>
    <div class="ag-art-label">HORTIKULTURA / CABAI</div>
  </div>
</div>
    """,
    unsafe_allow_html=True
)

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

st.sidebar.markdown("### 🎛️ FILTER DATA")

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

# MEMBUAT TIGA KOLOM STATISTIK
kpi1, kpi2, kpi3 = st.columns(
    3,
    gap="large"
)

# -----------------------------------------
# KARTU 1: TOTAL PRODUKSI
# -----------------------------------------

with kpi1:

    st.metric(
        label="🌶️ TOTAL PRODUKSI",
        value=f"{total_produksi:,.0f} Ton",
        help="Akumulasi seluruh produksi cabai berdasarkan filter."
    )

    st.caption(
        "Total hasil produksi seluruh komoditas terpilih."
    )


# -----------------------------------------
# KARTU 2: TOTAL LUAS PANEN
# -----------------------------------------

with kpi2:

    st.metric(
        label="🌾 TOTAL LUAS PANEN",
        value=f"{total_luas:,.0f} Ha",
        help="Akumulasi luas panen berdasarkan filter."
    )

    st.caption(
        "Total luas panen seluruh komoditas terpilih."
    )


# -----------------------------------------
# KARTU 3: PRODUKTIVITAS
# -----------------------------------------

with kpi3:

    st.metric(
        label="📊 PRODUKTIVITAS TERTIMBANG",
        value=f"{produktivitas:,.2f} Ton/Ha",
        help="Total produksi dibagi total luas panen."
    )

    st.caption(
        "Rasio produksi terhadap luas panen."
    )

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
    produksi,
    x="nama_bulan",
    y="produksi_ton",
    color="tahun",
    markers=True,

    category_orders={
        "nama_bulan": urutan_bulan
    },

    color_discrete_sequence=[
        "#365747",
        "#B94B40",
        "#A47B3D",
        "#466C89",
        "#79668E"
    ],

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

    plot_bgcolor="#FAF9F3",

    font=dict(
        family="Arial, sans-serif",
        size=12,
        color="#24352D"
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
        linecolor="#C5D2C5"
    ),

    yaxis=dict(
        title="Produksi (Ton)",
        rangemode="tozero",
        gridcolor="#E0E7DC",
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
        "2021": "#365747",
        "2022": "#B94B40",
        "2023": "#A47B3D",
        "2024": "#466C89",
        "2025": "#79668E"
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

    plot_bgcolor="#FAF9F3",

    font=dict(
        family="Arial, sans-serif",
        size=12,
        color="#24352D"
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
        linecolor="#C5D2C5"
    ),

    yaxis=dict(
        title="Produksi (Ton)",
        rangemode="tozero",
        gridcolor="#E0E7DC",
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
        "Cabai Besar": "#365747",
        "Cabai Keriting": "#A47B3D",
        "Cabai Rawit": "#B94B40"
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

    plot_bgcolor="#FAF9F3",

    font=dict(
        family="Arial, sans-serif",
        size=12,
        color="#24352D"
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
        linecolor="#C5D2C5"
    ),

    yaxis=dict(
        title="Produksi (Ton)",
        rangemode="tozero",
        gridcolor="#E0E7DC",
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
    luas,

    x="nama_bulan",
    y="luas_panen_ha",

    color="tahun",

    markers=True,

    category_orders={
        "nama_bulan": urutan_bulan
    },

    color_discrete_sequence=[
        "#365747",
        "#B94B40",
        "#A47B3D",
        "#466C89",
        "#79668E"
    ],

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

    plot_bgcolor="#FAF9F3",

    font=dict(
        family="Arial, sans-serif",
        size=12,
        color="#24352D"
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
        linecolor="#C5D2C5"
    ),

    yaxis=dict(
        title="Luas Panen (Ha)",
        rangemode="tozero",
        gridcolor="#E0E7DC",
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
    "Download Data CSV",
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
                        "Meningkat": "#23724E",
                        "Menurun": "#B94B40",
                        "Stabil": "#A47B3D"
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
                    plot_bgcolor="#FAF9F3",

                    font=dict(
                        family="Arial, sans-serif",
                        size=12,
                        color="#24352D"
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
                    gridcolor="#E0E7DC"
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
                "Cabai Besar": "#365747",
                "Cabai Keriting": "#A47B3D",
                "Cabai Rawit": "#B94B40"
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

            plot_bgcolor="#FAF9F3",

            font=dict(
                family="Arial, sans-serif",
                size=12,
                color="#24352D"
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

            gridcolor="#E0E7DC",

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
                "Cabai Besar": "#365747",
                "Cabai Keriting": "#A47B3D",
                "Cabai Rawit": "#B94B40"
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

            plot_bgcolor="#FAF9F3",

            font=dict(
                family="Arial, sans-serif",
                size=12,
                color="#24352D"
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
                        color="#17452D"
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
                "Cabai Besar": "#365747",
                "Cabai Keriting": "#A47B3D",
                "Cabai Rawit": "#B94B40"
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

            plot_bgcolor="#FAF9F3",

            font=dict(
                family="Arial, sans-serif",
                size=12,
                color="#24352D"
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
            linecolor="#C5D2C5"
        )

        # SUMBU Y
        fig_lahan.update_yaxes(
            title="Produktivitas (Ton/Ha)",
            rangemode="tozero",
            gridcolor="#E0E7DC",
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
                    "Cabai Besar": "#365747",
                    "Cabai Keriting": "#A47B3D",
                    "Cabai Rawit": "#B94B40"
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
                plot_bgcolor="#FAF9F3",

                font=dict(
                    family="Arial, sans-serif",
                    size=12,
                    color="#24352D"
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
                    linecolor="#C5D2C5"
                ),

                yaxis=dict(
                    title="Produktivitas (Ton/Ha)",
                    rangemode="tozero",
                    gridcolor="#E0E7DC",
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

        st.markdown("### 📄 Laporan PDF")

        st.caption(
            "Laporan penelitian berisi ringkasan statistik, "
            "produksi tahunan, dan kontribusi komoditas."
        )

        st.download_button(
            label="Download Laporan PDF",

            data=pdf_buffer.getvalue(),

            file_name="laporan_produksi_cabai_simalungun.pdf",

            mime="application/pdf",

            use_container_width=True,

            key="download_laporan_pdf"
        )


# DOWNLOAD EXCEL
with col_excel:

    with st.container(border=True):

        st.markdown("### 📊 Data Excel")

        st.caption(
            "Data produksi, ringkasan tahunan, dan "
            "ringkasan komoditas dalam format Excel."
        )

        st.download_button(
            label="Download Data Excel",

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
    "🔄 Muat Ulang Data",
    use_container_width=True
):

    st.cache_data.clear()
    st.rerun()

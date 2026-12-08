# -*- coding: utf-8 -*-
"""
EGY_TRADE — Egyptian Trade & Export Opportunities | Light Dashboard (PDF template design)
لوحة التجارة الخارجية المصرية — تصميم فاتح مطابق لقالب الـ PDF

Pages | الصفحات:
    Introduction · Overview · Import · Export · Countries · Products · Exchange Rate

RUN | التشغيل:
    pip install -r requirements.txt
    streamlit run app.py

DATA | البيانات:
    Star Schema CSV files in ./data beside this file (or set the EGY_TRADE_DATA_DIR environment
    variable, or edit STAR_SCHEMA_DIR below).

LAYOUT | التصميم:
    Designed on a 1920 x 1080 canvas. Every size below is written in "design pixels" and converted to
    calc(var(--u) * N) where --u = min(100vw / 1920, 100vh / 1080), so the dashboard scales as ONE unit
    to any viewport (no page scrolling) while charts stay interactive.
"""

from __future__ import annotations

import base64
import html
import os
import re
import warnings
from contextlib import contextmanager
from functools import cached_property
from pathlib import Path

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

warnings.filterwarnings("ignore", category=FutureWarning)

# =============================================================================
# 01. PAGE CONFIG & PROJECT INFO | إعدادات الصفحة ومعلومات المشروع
# =============================================================================
BASE_DIR = Path(__file__).resolve().parent
ASSETS_DIR = BASE_DIR / "assets"

_ICON = ASSETS_DIR / "logo_egytrade.png"
st.set_page_config(
    page_title="EGY_TRADE | Egyptian Trade & Export Opportunities",
    page_icon=str(_ICON) if _ICON.is_file() else "🌍",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# Data folder | مكان ملفات الـ CSV. Priority: env var -> original Windows path -> ./data -> ./Data
STAR_SCHEMA_DIR = Path(
    r"D:\courses\data analysis\Final Project\Egyptian-Trade-Export-Opportunities\Data\Star Schima"
)


def _resolve_data_dir() -> Path:
    env = os.environ.get("EGY_TRADE_DATA_DIR", "").strip()
    for cand in ([Path(env)] if env else []) + [STAR_SCHEMA_DIR, BASE_DIR / "data", BASE_DIR / "Data"]:
        try:
            if cand.exists():
                return cand
        except OSError:  # e.g. a Windows drive path on Linux/macOS
            continue
    return BASE_DIR / "data"


DATA_DIR = _resolve_data_dir()

PROJECT_NAME = "Egyptian Trade & Export Opportunities"
PROJECT_SHORT = "EGY_TRADE"
STUDY_PERIOD = "January 2021 – December 2025"
VALUE_UNIT = "US$"  # Currency of primaryValue | عملة القيم
DATA_SOURCE = "Star Schema CSV (Fact_EgyTrade + dimensions)"

# Instructor & team — taken from page 1 of the PDF template | المحاضر والفريق من صفحة 1 في القالب.
INSTRUCTOR = ("Dr : Amal Mahmoud", "Instructor")
TEAM = [
    ("Kirelus Yousef", "Team Leader"), ("Beniamin Masoud", "Team Member"), ("Salwa Abdelfatah", "Team Member"),
    ("Marian Ragaee", "Team Member"), ("Marwa Abozid", "Team Member"), ("Nahla Hefny", "Team Member"),
]

# =============================================================================
# 02. DESIGN SYSTEM | نظام التصميم (colors sampled from the PDF render)
# =============================================================================
COLORS = {
    # surfaces
    "bg": "#FCFDFA", "panel": "#DDE2E7", "card_gray": "#C8D1D9", "white": "#FFFFFF", "line": "#E1E6EA", "grid": "#E5E6E4",
    # text
    "ink": "#001C30", "ink_soft": "#3B5368", "muted": "#6B7F90",
    # filter / nav
    "filter": "#447BA3", "filter_hover": "#3A6C91",
    # flow semantics — Imports orange, Exports blue
    "import": "#FF9200", "import_map": "#DA8C3E",
    "export": "#447BA3", "export_line": "#4A7FF7", "export_map": "#1D90CF",
    # exchange rate / status
    "fx": "#7B5BD9", "pos": "#2E9E6B", "neg": "#D64545",
    # intro page
    "teal": "#116D6E", "navy": "#103A57", "title_orange": "#FF9A2E", "avatar_bg": "#ECF8FF",
}
# Donut palette sampled from the PDF pie chart | ألوان الدونات من الـ PDF.
DONUT_COLORS = ["#4A7FF7", "#AE8DF5", "#F3B86B", "#FFDE59", "#9FB3C8", "#C8D1D9"]
FONT = "Montserrat, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif"
MONTH_NAMES = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]

# Layout grid in design pixels (1920 x 1080 canvas) | أبعاد التصميم.
GRID = {
    "canvas_w": 1920, "canvas_h": 1080,
    "pad_t": 29, "pad_r": 42, "pad_b": 29, "pad_l": 30, "gap": 29,
    "nav_w": 281, "hdr_h": 103, "kpi_h": 105, "kpi_gap": 64, "card_gap": 24,
    "content_top": 11, "hdr_to_kpi": 26, "kpi_to_body": 36,
    "body_w": 1538, "body_h": 741,
}

_U_RE = re.compile(r"(?<![\w#.\-])(-?\d+(?:\.\d+)?)u(?![\w\-])")


def U(css: str) -> str:
    """Convert design-pixel tokens (e.g. '24u') into calc(var(--u)*24) | تحويل وحدات التصميم."""
    return _U_RE.sub(lambda m: f"calc(var(--u)*{m.group(1)})", css)


def _root_vars() -> str:
    return ":root{--u:min(calc(100vw / 1920), calc(100vh / 1080));--font:" + FONT + ";" + "".join(
        f"--{k}:{v};" for k, v in COLORS.items()) + "}"


BASE_CSS = U("""
html,body{margin:0!important;overflow:hidden!important;background:var(--bg)!important;}
body *:not([data-testid="stIconMaterial"]){font-family:var(--font);}
[data-testid="stApp"],[data-testid="stAppViewContainer"],[data-testid="stMain"]{background:var(--bg)!important;height:100vh!important;max-height:100vh!important;overflow:hidden!important;}
[data-testid="stHeader"],[data-testid="stToolbar"],[data-testid="stDecoration"],[data-testid="stStatusWidget"],footer{display:none!important;}
[data-testid="stMainBlockContainer"]{width:1920u!important;max-width:1920u!important;height:1080u!important;min-height:0!important;padding:0!important;
  margin:calc((100vh - 1080u) / 2) auto 0 auto!important;}
[data-testid="stMainBlockContainer"]>[data-testid="stVerticalBlock"]{display:flex!important;flex-direction:row!important;gap:29u!important;
  height:1080u!important;padding:29u 42u 29u 30u!important;box-sizing:border-box!important;}
[data-testid="stMainBlockContainer"]>[data-testid="stVerticalBlock"]>[data-testid="stElementContainer"]{display:none!important;}
[data-testid="stMainBlockContainer"]>[data-testid="stVerticalBlock"]>[data-testid="stLayoutWrapper"]{height:100%;min-width:0;}
[data-testid="stLayoutWrapper"]:has(>.st-key-nav){flex:none;width:281u;}
[data-testid="stLayoutWrapper"]:has(>.st-key-content){flex:1;min-width:0;}
[data-testid="stLayoutWrapper"]:has(>.st-key-intro){flex:none;width:1920u;min-width:1920u;height:1080u;margin:-29u -42u -29u -30u;}
[data-testid="stHorizontalBlock"]{flex-wrap:nowrap!important;}
[data-testid="stColumn"]{min-width:0!important;}
.stAlert{font-size:15u;}

/* ---------- Left navigation panel ---------- */
.st-key-nav{height:1022u;box-sizing:border-box;background:var(--panel);border-radius:46u;padding:23u 19u 22u 19u!important;gap:22u!important;display:flex;flex-direction:column;}
.st-key-nav .brand{display:flex;align-items:center;gap:10u;height:60u;padding-left:6u;margin-bottom:46u;}
.st-key-nav .brand img{width:58u;height:58u;border-radius:50%;object-fit:cover;}
.st-key-nav .brand span{font-size:25u;font-weight:800;color:var(--ink);letter-spacing:0.2u;}
.st-key-nav [data-testid="stElementContainer"]{width:100%;}
.st-key-nav button{width:100%;height:54u;min-height:54u;padding:0 10u;border-radius:999px;border:0!important;background:var(--card_gray);color:var(--ink);
  box-shadow:none;transition:background .18s ease,color .18s ease,transform .18s ease;}
.st-key-nav button *:not([data-testid="stIconMaterial"]){font-size:23u!important;font-weight:700!important;color:var(--ink)!important;line-height:1.2!important;}
.st-key-nav button:hover{background:#B9C5CF;transform:translateX(3u);}
.st-key-nav button[data-testid="stBaseButton-primary"]{background:var(--ink);}
.st-key-nav button[data-testid="stBaseButton-primary"] *{color:#fff!important;}
.st-key-nav button:focus{box-shadow:none!important;outline:none;}
[data-testid="stLayoutWrapper"]:has(>.st-key-nav_bottom){margin-top:auto;}
.st-key-nav_bottom{gap:12u!important;display:flex;flex-direction:column;}
.st-key-nav_bottom button,.st-key-nav_bottom [data-testid="stPopoverButton"]{height:44u!important;min-height:44u!important;width:100%;background:transparent!important;
  border:2u solid var(--card_gray)!important;border-radius:999px;}
.st-key-nav_bottom button *:not([data-testid="stIconMaterial"]){font-size:17u!important;font-weight:600!important;color:var(--ink_soft)!important;}
.st-key-nav_bottom button:hover{background:var(--card_gray)!important;}
.st-key-nav_bottom [data-testid="stPopover"]{width:100%;}

/* ---------- Content column ---------- */
.st-key-content{height:1022u;display:flex;flex-direction:column;gap:0!important;padding-top:11u;box-sizing:border-box;}
[data-testid="stLayoutWrapper"]:has(>.st-key-hdr){flex:none;height:103u;}
[data-testid="stLayoutWrapper"]:has(>.st-key-kpis){flex:none;height:105u;margin-top:26u;}
[data-testid="stLayoutWrapper"]:has(>.st-key-body){flex:1;min-height:0;margin-top:36u;}
.st-key-hdr{height:103u;box-sizing:border-box;background:var(--panel);border-radius:26u;padding:0 24u 0 30u!important;justify-content:center;}
.st-key-hdr [data-testid="stHorizontalBlock"]{align-items:center;gap:18u!important;}
.st-key-hdr .htitle{font-size:41u;font-weight:800;color:var(--ink);line-height:1.2;letter-spacing:0.3u;white-space:nowrap;}
.st-key-hdr .hsub{font-size:15u;font-weight:600;color:var(--ink_soft);margin-top:2u;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.st-key-hdr [data-testid="stPopover"]{width:100%;}
.st-key-hdr [data-testid="stPopoverButton"]{width:100%;height:54u;min-height:54u;border-radius:20u;border:0!important;background:var(--filter);color:#fff;padding:0 16u;
  transition:background .18s ease,transform .18s ease;box-shadow:none;justify-content:space-between;}
.st-key-hdr [data-testid="stPopoverButton"]:hover{background:var(--filter_hover);transform:translateY(-1u);}
.st-key-hdr [data-testid="stPopoverButton"] *{color:#fff!important;}
.st-key-hdr [data-testid="stPopoverButton"] *:not([data-testid="stIconMaterial"]){font-size:18u!important;font-weight:600!important;}
.st-key-hdr [data-testid="stPopoverButton"] p{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.st-key-hdr .stButton button{width:100%;height:54u;min-height:54u;border-radius:20u;background:#fff;border:2u solid var(--filter)!important;color:var(--ink);
  transition:background .18s ease,color .18s ease;}
.st-key-hdr .stButton button *{font-size:17u!important;font-weight:700!important;color:var(--filter)!important;}
.st-key-hdr .stButton button:hover{background:var(--filter);}
.st-key-hdr .stButton button:hover *{color:#fff!important;}
/* Clicking the chevron would swap the icon node mid-click and Streamlit would read it as an outside click: let the click hit the button itself. */
[data-testid="stPopoverButton"] [data-testid="stIconMaterial"]{pointer-events:none!important;}
[data-testid="stPopoverButton"]>div{width:100%;justify-content:space-between;}
[data-testid="stPopoverBody"]{min-width:400u;border-radius:18u!important;}

/* ---------- KPI row ---------- */
.st-key-kpis{height:105u;}
.st-key-kpis [data-testid="stHorizontalBlock"]{gap:64u!important;height:105u;}
.st-key-kpis [data-testid="stColumn"],.st-key-kpis [data-testid="stElementContainer"],.st-key-kpis [data-testid="stHtml"]{height:105u;}
.kpi{display:flex;align-items:center;gap:12u;height:105u;box-sizing:border-box;background:var(--card_gray);border-radius:26u;padding:0 20u 0 16u;
  transition:transform .18s ease,box-shadow .18s ease;}
.kpi:hover{transform:translateY(-3u);box-shadow:0 8u 18u rgba(0,28,48,.14);}
.kpi .ki{flex:none;width:46u;height:46u;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;font-size:22u;color:var(--ink);}
.kpi .kt{flex:1;min-width:0;text-align:right;}
.kpi .kl{font-size:12.5u;font-weight:600;color:var(--ink_soft);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:1.3;}
.kpi .kv{font-size:34u;font-weight:800;color:var(--ink);line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.kpi .kv.lg{font-size:30u;} .kpi .kv.md{font-size:25u;} .kpi .kv.ms{font-size:21u;} .kpi .kv.sm{font-size:18u;} .kpi .kv.xs{font-size:15u;line-height:1.15;white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;}
.kpi .kd{font-size:12u;font-weight:600;color:var(--ink_soft);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:1.3;}
.kpi .kd.up{color:var(--pos);} .kpi .kd.down{color:var(--neg);}

/* ---------- Body & chart cards ---------- */
.st-key-body{height:100%;display:flex;flex-direction:column;gap:24u!important;}
.st-key-body [data-testid="stHorizontalBlock"]{gap:24u!important;}
[class*="st-key-c_"]{position:relative;box-sizing:border-box;background:#fff;border:1px solid var(--line);border-radius:24u;padding:15u 18u 10u 18u!important;
  gap:0!important;display:flex;flex-direction:column;overflow:hidden;box-shadow:0 2u 10u rgba(0,28,48,.045);}
[class*="st-key-c_"] .ct{font-size:18u;font-weight:700;color:var(--ink);line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
[class*="st-key-c_"] .cs{font-size:12u;font-weight:500;color:var(--muted);line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
[class*="st-key-c_"]>[data-testid="stElementContainer"]:has([data-testid="stPlotlyChart"]){flex:1 1 0;min-height:0;}
[class*="st-key-c_"] [data-testid="stFullScreenFrame"],[class*="st-key-c_"] [data-testid="stPlotlyChart"]{height:100%!important;}
[class*="st-key-c_"] [data-testid="stHtml"]{width:100%;}
.st-key-c_fx_rec{background:var(--card_gray)!important;border:0!important;border-radius:40u!important;padding:22u 34u 14u 34u!important;box-shadow:none!important;}
.st-key-c_fx_rec .rec-t{font-size:26u;font-weight:800;color:var(--ink);line-height:1.2;margin-bottom:10u;}
.st-key-c_fx_rec .rec-grid{display:grid;grid-template-columns:1fr 1fr;gap:34u;}
.rec-h{font-size:15u;font-weight:800;letter-spacing:.6u;text-transform:uppercase;color:var(--ink_soft);margin-bottom:6u;}
.rec-list{list-style:none;margin:0;padding:0;}
.rec-list li{position:relative;padding-left:22u;margin-bottom:7u;font-size:15.5u;line-height:1.4;font-weight:500;color:var(--ink);}
.rec-list li::before{content:"";position:absolute;left:2u;top:7u;width:9u;height:9u;border-radius:50%;background:var(--filter);}
.rec-list.act li::before{background:var(--import);}
.ins-list{list-style:none;margin:6u 0 0 0;padding:0;}
.ins-list li{position:relative;padding-left:18u;margin-bottom:7u;font-size:13.5u;line-height:1.35;font-weight:500;color:var(--ink);}
.ins-list li::before{content:"";position:absolute;left:1u;top:6u;width:8u;height:8u;border-radius:50%;background:var(--filter);}
.card-note{font-size:12u;color:var(--muted);margin-top:4u;line-height:1.35;}
/* segmented control (map metric) pinned to the card's top-right corner */
.st-key-ct_map_metric,.st-key-pr_map_metric{position:absolute!important;top:11u;right:16u;width:auto!important;z-index:5;}
.st-key-ct_map_metric button,.st-key-pr_map_metric button{min-height:30u!important;height:30u!important;padding:0 14u!important;}
.st-key-ct_map_metric button *,.st-key-pr_map_metric button *{font-size:13u!important;font-weight:600!important;}

/* ---------- Introduction page ---------- */
.st-key-intro{position:relative;flex:none!important;width:1920u!important;min-width:1920u;height:1080u;padding:0!important;gap:0!important;}
.intro{box-sizing:border-box;width:1920u;height:1080u;padding:58u 62u 40u 62u;display:grid;grid-template-rows:481u 138u 1fr;row-gap:28u;}
.intro .hero{position:relative;border-radius:30u;overflow:hidden;background-size:cover;background-position:center 52%;background-color:#0B4A63;box-shadow:0 10u 30u rgba(0,28,48,.18);}
.intro .hero .bg{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;object-position:center 52%;}
.intro .hero .shade{position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,22,40,.55) 0%,rgba(0,22,40,.10) 62%,rgba(0,22,40,0) 100%);}
.intro .hero-txt{position:relative;padding:44u 0 0 44u;color:#fff;text-shadow:0 3u 12u rgba(0,0,0,.55);}
.intro .h1{font-size:84u;font-weight:800;line-height:1.05;letter-spacing:1u;}
.intro .h2{font-size:38u;font-weight:700;line-height:1.25;margin-top:6u;}
.intro .h3{font-size:36u;font-weight:700;color:var(--title_orange);margin-top:8u;}
.intro .logos{position:absolute;top:30u;right:36u;display:flex;gap:20u;}
.intro .logos .lg{width:140u;height:140u;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 4u 14u rgba(0,0,0,.25);overflow:hidden;}
.intro .logos .lg img{max-width:66%;max-height:66%;object-fit:contain;}
.intro .logos .lg.full img{max-width:100%;max-height:100%;width:100%;height:100%;object-fit:cover;}
.intro .inst,.intro .mem{display:flex;align-items:center;gap:22u;background:linear-gradient(90deg,var(--teal),var(--navy));color:#fff;box-sizing:border-box;}
.intro .inst{border-radius:30u;padding:0 22u;}
.intro .team{display:grid;grid-template-columns:repeat(3,1fr);grid-auto-rows:1fr;column-gap:160u;row-gap:16u;padding:0 4u;}
.intro .mem{border-radius:26u;padding:0 18u;transition:transform .18s ease,box-shadow .18s ease;}
.intro .mem:hover,.intro .inst:hover{transform:translateY(-3u);box-shadow:0 10u 24u rgba(0,28,48,.25);}
.intro .av{flex:none;width:84u;height:84u;border-radius:50%;background:var(--avatar_bg);display:flex;align-items:center;justify-content:center;}
.intro .mem .av{width:72u;height:72u;}
.intro .av{position:relative;overflow:hidden;}
.intro .av::before{content:"";position:absolute;width:32%;height:32%;left:34%;top:20%;border-radius:50%;background:var(--ink);}
.intro .av::after{content:"";position:absolute;width:62%;height:36%;left:19%;bottom:-6%;border-radius:50% 50% 0 0;background:var(--ink);}
.intro .nm{font-size:34u;font-weight:700;line-height:1.15;}
.intro .mem .nm{font-size:29u;}
.intro .rl{font-family:Georgia,"Times New Roman",serif!important;font-style:italic;font-size:29u;line-height:1.2;opacity:.95;}
.intro .mem .rl{font-size:26u;}
.st-key-start{position:absolute!important;left:104u;top:392u;width:372u;z-index:6;}
.st-key-start button{height:62u;min-height:62u;border-radius:999px;border:0!important;background:var(--title_orange);transition:transform .18s ease,box-shadow .18s ease,background .18s ease;
  box-shadow:0 6u 18u rgba(0,0,0,.3);}
.st-key-start button:hover{background:#FFAE57;transform:translateY(-2u);}
.st-key-start button *{font-size:22u!important;font-weight:800!important;color:var(--ink)!important;}

/* ---------- Native widgets inside popovers (filters) ---------- */
[data-testid="stPopoverBody"] label p{font-size:14px;font-weight:600;color:var(--ink);}
[data-baseweb="popover"] li{font-size:14px;}
[data-baseweb="tag"]{background:var(--filter)!important;}
[data-baseweb="tag"] *{color:#fff!important;}
""")


def build_css(card_heights: dict[str, int] | None = None) -> str:
    """Root variables + base CSS + page geometry (card heights in design px) | الأنماط + أبعاد الصفحة."""
    geo = "".join(f'[data-testid="stLayoutWrapper"]:has(>.st-key-c_{k}),.st-key-c_{k}{{height:{h}u!important;flex:none!important;}}' for k, h in (card_heights or {}).items())
    return f"<style>@import url('https://fonts.googleapis.com/css2?family=Montserrat:wght@500;600;700;800&display=swap');{_root_vars()}{BASE_CSS}{U(geo)}</style>"


@st.cache_data(show_spinner=False)
def asset_uri(name: str) -> str | None:
    """Image in ./assets as a data URI | صورة من مجلد assets كـ data URI."""
    path = ASSETS_DIR / name
    if not path.is_file():
        return None
    mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}.get(path.suffix.lower(), "image/png")
    try:
        return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")
    except OSError:
        return None


# =============================================================================
# 03. DATA SCHEMA (preserved from the original app) | هيكل البيانات
# =============================================================================
TABLE_FILES = {
    "fact": "Fact_EgyTrade.csv", "date": "Dim_date.csv", "rates": "Dim_rate.csv",
    "flow": "Dim_Flow.csv", "countries": "Dim_Countries.csv", "region": "Dim_Regions.csv",
    "items": "Dim_Items.csv", "category": "Dim_Category.csv", "units": "Dim_Units.csv",
}

# Column aliases (case/name differences) | مرادفات أسماء الأعمدة.
COLUMN_ALIASES = {
    "fact": {
        "Date_ID": ["date_id"], "Rate_ID": ["rate_id"], "Flow_ID": ["flow_id", "Flow_Id"],
        "Country_ID": ["country_id", "Country_Id"], "Region_ID": ["region_id", "Region_Id"],
        "Item_ID": ["item_id", "Items_Id"], "Category_Id": ["category_id", "Category_ID"],
        "Unit_ID": ["unit_id"], "Trade_Date": ["trade_date", "Date"],
        "qty": ["quantity", "Qty"], "netWgt": ["netwgt", "NetWgt", "net_weight"],
        "primaryValue": ["PrimaryValue", "value", "Value", "Trade_Value"],
        "Unit_Price": ["unit_price", "UnitPrice"], "Kg_Price": ["kg_price", "KgPrice"],
    },
    "date": {
        "Date_ID": ["date_id"], "Trade_Date": ["trade_date", "date", "Date"],
        "Trade_Year": ["trade_year", "Year", "year"], "Trade_Month": ["trade_month", "Month", "month"],
        "Trade_Quarter": ["trade_quarter", "Quarter", "quarter"],
        "Month_Name": ["month_name"], "Year_Month": ["year_month"],
    },
    "rates": {
        "Rate_ID": ["rate_id"], "Trade_Date": ["trade_date", "date", "Date", "Date_Rate"],
        "Inflation_Rate": ["inflation_rate", "Inflation rate"],
        "Currency": ["currency"], "Exchange_Rate": ["exchange_rate", "Exchange rate"],
    },
    "flow": {"Flow_ID": ["flow_id", "Flow_Id"], "flowDesc": ["flowdesc", "FlowDesc", "Trade_Flow"]},
    "countries": {
        "Country_ID": ["country_id", "Country_Id"], "partnerCode": ["PartnerCode", "partner_code"],
        "partnerISO": ["PartnerISO", "ISO3"], "partnerDesc": ["Country", "country", "Partner"],
    },
    "region": {"Region_ID": ["region_id", "Region_Id"], "Region": ["region", "Region_Name", "region_name"]},
    "items": {
        "Item_ID": ["item_id", "Item_Id", "Items_Id"], "cmdCode": ["CmdCode", "Hs_Code", "HS_Code", "hs_code"],
        "cmdDesc": ["CmdDesc", "Item", "Item_Desc", "Description", "item_desc"],
    },
    "category": {"Category_Id": ["category_id", "Category_ID"], "Category_Name": ["category_name", "Category", "category"]},
    "units": {"Unit_ID": ["unit_id"], "qtyUnitAbbr": ["QtyUnitAbbr", "qty_unit_abbr", "Unit"]},
}
PRIMARY_KEYS = {
    "date": "Date_ID", "rates": "Rate_ID", "flow": "Flow_ID", "countries": "Country_ID",
    "region": "Region_ID", "items": "Item_ID", "category": "Category_Id", "units": "Unit_ID",
}
FOREIGN_KEYS = {
    "Date_ID": ("date", "Date_ID"), "Rate_ID": ("rates", "Rate_ID"),
    "Flow_ID": ("flow", "Flow_ID"), "Country_ID": ("countries", "Country_ID"),
    "Region_ID": ("region", "Region_ID"), "Item_ID": ("items", "Item_ID"),
    "Category_Id": ("category", "Category_Id"), "Unit_ID": ("units", "Unit_ID"),
}



# =============================================================================
# 04. DATA ENGINE (preserved) | تحميل البيانات وتجهيز الموديل
# =============================================================================
def normalize_columns(df: pd.DataFrame, table_name: str) -> pd.DataFrame:
    """Rename known aliases to canonical names | توحيد أسماء الأعمدة."""
    result = df.copy()
    lookup = {str(col).strip().lower(): col for col in result.columns}
    rename = {}
    for canonical, alternatives in COLUMN_ALIASES.get(table_name, {}).items():
        if canonical in result.columns:
            continue
        for candidate in [canonical] + alternatives:
            original = lookup.get(candidate.strip().lower())
            if original is not None:
                rename[original] = canonical
                break
    return result.rename(columns=rename) if rename else result


# Only the Fact table is mandatory; any missing dimension is skipped with a warning
# جدول الفاكت فقط إجباري؛ أي بُعد ناقص يتم تخطيه مع تنبيه بدل إيقاف التطبيق.
REQUIRED_TABLES = ("fact",)
FILE_HINTS = {"fact": ["fact"], "date": ["date"], "rates": ["rate", "inflation", "exchange"], "flow": ["flow"],
              "countries": ["countr"], "region": ["region"], "items": ["item"], "category": ["categor"], "units": ["unit"]}


def find_table_file(folder: Path, key: str, filename: str) -> Path | None:
    """Exact name first, then a case-insensitive keyword match | الاسم الدقيق ثم بحث بالكلمة."""
    exact = folder / filename
    if exact.is_file():
        return exact
    for path in sorted(folder.glob("*.csv")):
        low = path.name.lower()
        prefix_ok = low.startswith("fact") if key == "fact" else low.startswith("dim")
        if prefix_ok and any(h in low for h in FILE_HINTS.get(key, [key])):
            return path
    return None


@st.cache_resource(show_spinner="Loading Star Schema CSV files...")
def load_tables(data_dir: str) -> dict[str, pd.DataFrame]:
    """Load the available tables once (cached) | تحميل الجداول المتاحة مرة واحدة."""
    folder = Path(data_dir)
    if not folder.exists():
        raise FileNotFoundError(
            f"Data folder not found: {folder}\n"
            "Place the CSV files in ./data beside app.py or edit STAR_SCHEMA_DIR."
        )
    tables, missing = {}, []
    for key, filename in TABLE_FILES.items():
        file_path = find_table_file(folder, key, filename)
        if file_path is None:
            missing.append(filename)
            continue
        try:
            frame = pd.read_csv(file_path, encoding="utf-8-sig", sep=None, engine="python") \
                if key == "rates" else pd.read_csv(file_path, low_memory=False, encoding="utf-8-sig")
        except UnicodeDecodeError:
            frame = pd.read_csv(file_path, low_memory=False, encoding="cp1252")
        tables[key] = normalize_columns(frame, key)
    if any(k not in tables for k in REQUIRED_TABLES):
        raise FileNotFoundError(f"Fact table not found in {folder}. Files seen: "
                                + ", ".join(p.name for p in sorted(folder.glob('*.csv'))[:15]))
    tables["_missing"] = pd.DataFrame({"file": missing})
    return tables


def merge_model(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Join dimensions to the Fact table and derive fields | ربط الأبعاد بالفاكت."""
    fact = tables["fact"].copy()
    merge_specs = [
        ("date", "Date_ID", "Date_ID"), ("rates", "Rate_ID", "Rate_ID"),
        ("flow", "Flow_ID", "Flow_ID"), ("countries", "Country_ID", "Country_ID"),
        ("region", "Region_ID", "Region_ID"), ("items", "Item_ID", "Item_ID"),
        ("category", "Category_Id", "Category_Id"), ("units", "Unit_ID", "Unit_ID"),
    ]
    for table_name, fact_key, dim_key in merge_specs:
        dim = tables.get(table_name)
        if dim is None or fact_key not in fact.columns or dim_key not in dim.columns:
            continue
        # Duplicate dimension keys must not multiply Fact rows | منع تضاعف الصفوف.
        dim_use = dim.drop_duplicates(subset=[dim_key]).copy()
        keep = [c for c in dim_use.columns if c == dim_key or c not in fact.columns]
        fact = fact.merge(dim_use[keep], how="left", left_on=fact_key, right_on=dim_key,
                          suffixes=("", f"_{table_name}"), validate="many_to_one")

    friendly = {
        "Trade_Date": ["Trade_Date_date", "Date", "date"],
        "flowDesc": ["flowDesc_flow", "Trade_Flow"],
        "partnerDesc": ["Country", "country", "partnerDesc_countries", "Partner"],
        "partnerISO": ["ISO3", "partnerISO_countries"],
        "Region": ["region", "Region_region", "Region_Name"],
        "cmdCode": ["Hs_Code", "HS_Code", "cmdCode_items"],
        "cmdDesc": ["Item", "Item_Desc", "Description", "cmdDesc_items"],
        "Category_Name": ["Category", "category", "Category_Name_category"],
        "qtyUnitAbbr": ["Unit", "qtyUnitAbbr_units"],
        "Exchange_Rate": ["Exchange rate", "exchange_rate"],
        "Inflation_Rate": ["Inflation rate", "inflation_rate"],
    }
    for target, candidates in friendly.items():
        if target not in fact.columns:
            for candidate in candidates:
                if candidate in fact.columns:
                    fact[target] = fact[candidate]
                    break

    # Flow labels -> exactly "Import" / "Export" | توحيد تسمية الحركة.
    if "flowDesc" in fact.columns:
        low = fact["flowDesc"].astype(str).str.strip().str.lower()
        fact["flowDesc"] = np.where(low.str.startswith("exp"), "Export",
                                    np.where(low.str.startswith("imp"), "Import", fact["flowDesc"].astype(str)))

    # Dates | التواريخ.
    if "Trade_Date" in fact.columns:
        fact["Trade_Date"] = pd.to_datetime(fact["Trade_Date"], errors="coerce")
    elif "Trade_Year" in fact.columns and "Trade_Month" in fact.columns:
        fact["Trade_Date"] = pd.to_datetime(
            dict(year=pd.to_numeric(fact["Trade_Year"], errors="coerce"),
                 month=pd.to_numeric(fact["Trade_Month"], errors="coerce"), day=1), errors="coerce")
    if "Trade_Date" in fact.columns:
        fact["Trade_Year"] = fact["Trade_Date"].dt.year
        fact["Trade_Month"] = fact["Trade_Date"].dt.month
        fact["Year_Month"] = fact["Trade_Date"].dt.strftime("%Y-%m")  # NaN when the date is invalid | NaN لو التاريخ غير صالح

    # Numbers first, then calculations | تحويل المقاييس لأرقام.
    for col in ["qty", "netWgt", "primaryValue", "Unit_Price", "Kg_Price", "Exchange_Rate", "Inflation_Rate"]:
        if col in fact.columns:
            fact[col] = pd.to_numeric(fact[col], errors="coerce")

    # Prices only when absent; zero denominators stay NaN (never faked)
    # الأسعار فقط عند غيابها؛ المقام صفر يبقى NaN بدون اختلاق قيم.
    if "Unit_Price" not in fact.columns and {"primaryValue", "qty"}.issubset(fact.columns):
        fact["Unit_Price"] = fact["primaryValue"] / fact["qty"].replace(0, np.nan)
    if "Kg_Price" not in fact.columns and {"primaryValue", "netWgt"}.issubset(fact.columns):
        fact["Kg_Price"] = fact["primaryValue"] / fact["netWgt"].replace(0, np.nan)
    return fact


@st.cache_resource(show_spinner=False)
def prepare_data(data_dir: str):
    """Tables + analytical model (cached) | الجداول والموديل التحليلي."""
    tables = load_tables(data_dir)
    return tables, merge_model(tables)


@st.cache_data(show_spinner=False)
def quality_report(data_dir: str) -> pd.DataFrame:
    """Data-quality checks required by the spec | فحوص جودة البيانات."""
    tables, model = prepare_data(data_dir)
    fact = tables["fact"]
    rows = [("Fact rows", len(fact), "")]
    rows.append(("Duplicate Fact records", int(fact.duplicated().sum()), "Exact duplicate rows"))
    for col in ["primaryValue", "Trade_Date", "partnerDesc", "cmdCode", "flowDesc"]:
        if col in model.columns:
            rows.append((f"Null {col}", int(model[col].isna().sum()), ""))
    if "qty" in model.columns:
        rows.append(("Zero / null quantity", int((model["qty"].fillna(0) == 0).sum()), "Unit price left empty"))
    if "netWgt" in model.columns:
        rows.append(("Zero / null net weight", int((model["netWgt"].fillna(0) == 0).sum()), "Kg price left empty"))
    if "Trade_Date" in model.columns:
        rows.append(("Invalid trade dates", int(model["Trade_Date"].isna().sum()), ""))
    if "cmdCode" in model.columns:
        bad = ~model["cmdCode"].astype(str).str.strip().str.fullmatch(r"\d{2,10}")
        rows.append(("Non-numeric HS codes", int(bad.sum()), "Expected 2–10 digits"))
    if "flowDesc" in model.columns:
        rows.append(("Flow not Import/Export", int((~model["flowDesc"].isin(["Import", "Export"])).sum()), ""))
    unmatched = 0
    for fk, (dim_name, dim_key) in FOREIGN_KEYS.items():
        dim = tables.get(dim_name)
        if dim is not None and fk in fact.columns and dim_key in dim.columns:
            unmatched += int((~fact[fk].dropna().isin(dim[dim_key])).sum())
    rows.append(("Unmatched foreign keys", unmatched, "Fact keys missing in dimensions"))
    return pd.DataFrame(rows, columns=["Check", "Count", "Note"])



# 06. HELPERS | دوال مساعدة
# =============================================================================
def compact(value) -> str:
    """K / M / B formatting (calculations keep raw values) | تنسيق الأرقام."""
    try:
        x = float(value)
    except (TypeError, ValueError):
        return "—"
    if not np.isfinite(x):
        return "—"
    sign, x = ("-" if x < 0 else ""), abs(x)
    for limit, suffix in ((1e12, "T"), (1e9, "B"), (1e6, "M"), (1e3, "K")):
        if x >= limit:
            return f"{sign}{x / limit:,.2f}{suffix}"
    return f"{sign}{x:,.2f}"


def pct_text(value, signed: bool = True) -> str:
    """Percent text, em dash if undefined | نسبة مئوية أو شرطة لو غير معرّفة."""
    try:
        x = float(value)
    except (TypeError, ValueError):
        return "—"
    if not np.isfinite(x):
        return "—"
    return f"{x:+,.1f}%" if signed else f"{x:,.1f}%"


def pct_change(new, old) -> float:
    """((new-old)/old)*100, NaN when old is zero | نسبة التغير."""
    try:
        new, old = float(new), float(old)
    except (TypeError, ValueError):
        return float("nan")
    return (new - old) / old * 100 if old else float("nan")


def safe_sum(df: pd.DataFrame, col: str) -> float:
    return float(pd.to_numeric(df[col], errors="coerce").fillna(0).sum()) if col in df else 0.0


def flow_data(df: pd.DataFrame, flow: str) -> pd.DataFrame:
    """Rows of one flow only | صفوف حركة واحدة."""
    if "flowDesc" not in df:
        return df.iloc[0:0]
    return df[df["flowDesc"] == flow]


def nunique(df: pd.DataFrame, *cols: str) -> int:
    """Distinct count on the first available column | عدد القيم المميزة."""
    for col in cols:
        if col in df.columns:
            return int(df[col].nunique())
    return 0


def years_in(df: pd.DataFrame) -> list[int]:
    if "Trade_Year" not in df:
        return []
    return sorted(pd.to_numeric(df["Trade_Year"], errors="coerce").dropna().astype(int).unique().tolist())


def pivot_flow(df: pd.DataFrame, index: str, measure: str = "primaryValue") -> pd.DataFrame:
    """Index × [Import, Export, Balance, Total] | جدول استيراد/تصدير/ميزان لكل فهرس."""
    cols = ["Import", "Export", "Balance", "Total"]
    if df.empty or not {index, "flowDesc", measure}.issubset(df.columns):
        return pd.DataFrame(columns=cols)
    p = df.pivot_table(index=index, columns="flowDesc", values=measure, aggfunc="sum", fill_value=0)
    for flow in ("Import", "Export"):
        if flow not in p.columns:
            p[flow] = 0.0
    p = p[["Import", "Export"]].astype(float)
    p["Balance"] = p["Export"] - p["Import"]
    p["Total"] = p["Export"] + p["Import"]
    return p.sort_index()


def totals(df: pd.DataFrame) -> tuple[float, float]:
    """(imports, exports) | إجمالي الاستيراد والتصدير."""
    if df.empty or "flowDesc" not in df:
        return 0.0, 0.0
    s = df.groupby("flowDesc")["primaryValue"].sum()
    return float(s.get("Import", 0.0)), float(s.get("Export", 0.0))


def top_share(data: pd.DataFrame, key: str, by: str = "partnerDesc") -> pd.Series:
    """Largest single-partner share (%) per key | أكبر حصة لشريك واحد لكل عنصر."""
    if data.empty or not {key, by, "primaryValue"}.issubset(data.columns):
        return pd.Series(dtype=float)
    g = data.groupby([key, by])["primaryValue"].sum()
    return g.groupby(level=0).max() / g.groupby(level=0).sum().replace(0, np.nan) * 100


def hhi(values) -> float:
    """Herfindahl-Hirschman index (0–10,000) | مؤشر التركز."""
    v = pd.Series(values, dtype=float).clip(lower=0)
    s = v.sum()
    return float(((v / s) ** 2).sum() * 10000) if s else float("nan")



# =============================================================================
# 07. ANALYTICS | الحسابات التحليلية
# =============================================================================
def last_two_years(df: pd.DataFrame):
    """(current, previous) years inside the selection | آخر سنتين في الاختيار."""
    ys = years_in(df)
    return (ys[-1], ys[-2]) if len(ys) >= 2 else (None, None)


def flow_growth(df: pd.DataFrame, flow: str) -> tuple[float, int | None, int | None]:
    """Growth of one flow, last year vs previous year | نمو آخر سنة مقابل السابقة."""
    cur, prev = last_two_years(df)
    if cur is None:
        return float("nan"), None, None
    d = flow_data(df, flow)
    a = safe_sum(d[d["Trade_Year"] == cur], "primaryValue")
    b = safe_sum(d[d["Trade_Year"] == prev], "primaryValue")
    return pct_change(a, b), cur, prev


def seasonal(df: pd.DataFrame) -> pd.DataFrame:
    """Average monthly value across years (Import/Export) | المتوسط الشهري عبر السنوات."""
    if df.empty or not {"Trade_Year", "Trade_Month", "flowDesc", "primaryValue"}.issubset(df.columns):
        return pd.DataFrame(columns=["Import", "Export", "Total"])
    p = df.pivot_table(index=["Trade_Year", "Trade_Month"], columns="flowDesc", values="primaryValue",
                       aggfunc="sum", fill_value=0)
    for flow in ("Import", "Export"):
        if flow not in p.columns:
            p[flow] = 0.0
    s = p[["Import", "Export"]].groupby(level=1).mean()
    s["Total"] = s["Import"] + s["Export"]
    return s.sort_index()


def country_table(df: pd.DataFrame) -> pd.DataFrame:
    """One row per partner: Imports, Exports, Total, Balance, quantities, products
    صف لكل دولة: استيراد/تصدير/إجمالي/ميزان/كميات/عدد المنتجات."""
    if df.empty or not {"partnerDesc", "flowDesc", "primaryValue"}.issubset(df.columns):
        return pd.DataFrame()
    p = pivot_flow(df, "partnerDesc")
    if "qty" in df.columns:
        q = df.pivot_table(index="partnerDesc", columns="flowDesc", values="qty", aggfunc="sum", fill_value=0)
        p["Import Qty"] = q.get("Import", 0)
        p["Export Qty"] = q.get("Export", 0)
    else:
        p["Import Qty"], p["Export Qty"] = 0.0, 0.0
    pc = "cmdCode" if "cmdCode" in df.columns else "Item_ID"
    p["Products"] = df.groupby("partnerDesc")[pc].nunique() if pc in df.columns else 0
    p["Import Products"] = flow_data(df, "Import").groupby("partnerDesc")[pc].nunique() if pc in df.columns else 0
    p["Export Products"] = flow_data(df, "Export").groupby("partnerDesc")[pc].nunique() if pc in df.columns else 0
    p[["Import Products", "Export Products"]] = p[["Import Products", "Export Products"]].fillna(0)
    if "partnerISO" in df.columns:
        iso = df.drop_duplicates("partnerDesc").set_index("partnerDesc")["partnerISO"]
        p["ISO"] = iso.reindex(p.index).astype(str).str.upper().str.strip()
    else:
        p["ISO"] = ""
    return p.reset_index().rename(columns={"partnerDesc": "Country"})


def product_matrix(df: pd.DataFrame) -> pd.DataFrame:
    """Product-level performance matrix (HS code) | مصفوفة أداء المنتجات.

    Balance class (transparent rule | قاعدة واضحة): |balance| ≤ 5% of total trade = Balanced,
    otherwise Surplus (>0) or Deficit (<0). Growth = last selected year vs the previous one.
    """
    if df.empty or not {"cmdCode", "flowDesc", "primaryValue"}.issubset(df.columns):
        return pd.DataFrame()
    pm = pivot_flow(df, "cmdCode")
    desc = (df.drop_duplicates("cmdCode").set_index("cmdCode")["cmdDesc"]
            if "cmdDesc" in df.columns else pd.Series(dtype=str))
    pm.insert(0, "Description", desc.reindex(pm.index).fillna("").astype(str))
    cur, prev = last_two_years(df)
    pm["Import Growth %"], pm["Export Growth %"] = np.nan, np.nan
    if cur is not None:
        yy = df[df["Trade_Year"].isin([cur, prev])].pivot_table(
            index="cmdCode", columns=["flowDesc", "Trade_Year"], values="primaryValue", aggfunc="sum", fill_value=0)

        def col(flow, year):
            return yy[(flow, year)].reindex(pm.index).fillna(0) if (flow, year) in yy.columns else pd.Series(0.0, index=pm.index)

        for flow in ("Import", "Export"):
            a, b = col(flow, cur), col(flow, prev)
            pm[f"{flow} Growth %"] = np.where(b > 0, (a - b) / b.replace(0, np.nan) * 100, np.nan)
    price = "Unit_Price" if "Unit_Price" in df.columns else ("Kg_Price" if "Kg_Price" in df.columns else None)
    pm["Median Unit Price"] = (df.groupby("cmdCode")[price].median().reindex(pm.index)
                               if price else np.nan)
    imp, exp = flow_data(df, "Import"), flow_data(df, "Export")
    pm["Import Suppliers"] = imp.groupby("cmdCode")["partnerDesc"].nunique().reindex(pm.index).fillna(0) if "partnerDesc" in df.columns else 0
    pm["Export Markets"] = exp.groupby("cmdCode")["partnerDesc"].nunique().reindex(pm.index).fillna(0) if "partnerDesc" in df.columns else 0
    pm["Top Supplier Share %"] = top_share(imp, "cmdCode").reindex(pm.index)
    pm["Top Market Share %"] = top_share(exp, "cmdCode").reindex(pm.index)
    share = (pm["Balance"].abs() / pm["Total"].replace(0, np.nan)).fillna(0)
    pm["Balance Class"] = np.where(share <= .05, "Balanced Trade", np.where(pm["Balance"] > 0, "Trade Surplus", "Trade Deficit"))
    pm["Both Directions"] = (pm["Import"] > 0) & (pm["Export"] > 0)
    return pm


OPPORTUNITY_RULES = {
    "High Import / Low Export": "Import ≥ 75th percentile of imported products AND exports < 25% of imports → domestic-production candidates.",
    "High Export / Growing Export": "Export ≥ 75th percentile of exported products AND export growth > 0 → strong performers.",
    "Growing Export / Diversified Markets": "Export growth > 0 AND ≥ 5 destination markets → expansion potential (inferred).",
    "High Import Dependency": "Import ≥ 75th percentile AND largest supplier ≥ 60% of the product's imports → diversify suppliers.",
    "Export Decline": "Export growth < 0 AND export ≥ median exported product → needs investigation.",
}


def opportunity_masks(pm: pd.DataFrame) -> dict[str, pd.Series]:
    """Boolean mask per opportunity class | قناع منطقي لكل تصنيف فرص."""
    if pm.empty:
        return {k: pd.Series(dtype=bool) for k in OPPORTUNITY_RULES}
    imp_q = pm.loc[pm["Import"] > 0, "Import"].quantile(.75) if (pm["Import"] > 0).any() else np.inf
    exp_pos = pm.loc[pm["Export"] > 0, "Export"]
    exp_q = exp_pos.quantile(.75) if len(exp_pos) else np.inf
    exp_med = exp_pos.median() if len(exp_pos) else np.inf
    return {
        "High Import / Low Export": (pm["Import"] >= imp_q) & (pm["Export"] < .25 * pm["Import"]),
        "High Export / Growing Export": (pm["Export"] >= exp_q) & (pm["Export Growth %"] > 0),
        "Growing Export / Diversified Markets": (pm["Export Growth %"] > 0) & (pm["Export Markets"] >= 5),
        "High Import Dependency": (pm["Import"] >= imp_q) & (pm["Top Supplier Share %"] >= 60),
        "Export Decline": (pm["Export Growth %"] < 0) & (pm["Export"] >= exp_med),
    }


# ----- Insights (all numbers computed from the filtered data) | استنتاجات ديناميكية -----



def fx_profile(tables: dict[str, pd.DataFrame] | None) -> dict:
    """Describe the exchange-rate dataset: currency, frequency, gaps | وصف بيانات سعر الصرف."""
    info = {"currency": "Not specified", "frequency": "Unknown", "range": "—", "missing": "—", "type": "Not specified in the dataset"}
    rates = (tables or {}).get("rates")
    if rates is None or rates.empty:
        return info
    if "Currency" in rates.columns and rates["Currency"].notna().any():
        info["currency"] = ", ".join(sorted(rates["Currency"].dropna().astype(str).unique())[:4])
    if "Trade_Date" in rates.columns:
        d = pd.to_datetime(rates["Trade_Date"], errors="coerce").dropna().sort_values().drop_duplicates()
        if len(d) > 1:
            gap = d.diff().dt.days.median()
            info["frequency"] = "Monthly" if 26 <= gap <= 32 else ("Daily" if gap <= 2 else f"~{gap:.0f} days")
            info["range"] = f"{d.min():%b %Y} – {d.max():%b %Y}"
            expected = pd.period_range(d.min(), d.max(), freq="M")
            info["missing"] = f"{len(expected.difference(d.dt.to_period('M').unique()))} missing months"
    return info


# =============================================================================


@st.cache_data(show_spinner=False)
def product_options(data_dir: str) -> dict[str, str]:
    """{'HS code · description': code} from Dim_Items | قائمة المنتجات للفلتر."""
    tables, model = prepare_data(data_dir)
    src = tables.get("items")
    if src is None or "cmdCode" not in src.columns:
        src = model[[c for c in ("cmdCode", "cmdDesc") if c in model.columns]].drop_duplicates()
    if "cmdCode" not in src.columns:
        return {}
    desc = src["cmdDesc"].astype(str) if "cmdDesc" in src.columns else ""
    labels = src["cmdCode"].astype(str) + " · " + (desc.str.slice(0, 60) if "cmdDesc" in src.columns else "")
    return dict(zip(labels, src["cmdCode"].astype(str)))





# =============================================================================
# 09. GROWTH & RANKING ANALYTICS | حسابات النمو والترتيب
# =============================================================================
def monthly_series(df: pd.DataFrame, flow: str | None = None) -> pd.Series:
    """Continuous monthly totals; months without records = 0 | سلسلة شهرية متصلة."""
    if df.empty or not {"Year_Month", "primaryValue"}.issubset(df.columns):
        return pd.Series(dtype=float)
    ym = df["Year_Month"].dropna()
    if ym.empty:
        return pd.Series(dtype=float)
    d = flow_data(df, flow) if flow else df
    s = d.groupby("Year_Month")["primaryValue"].sum()
    return s.reindex(pd.period_range(ym.min(), ym.max(), freq="M").astype(str), fill_value=0.0)


def growth_series(s: pd.Series, lag: int) -> pd.Series:
    """(value / value[t-lag] − 1) × 100; undefined when the base is zero | نمو مقابل الفترة السابقة."""
    prev = s.shift(lag)
    return (s / prev.where(prev > 0) - 1) * 100


def yoy_like_for_like(df: pd.DataFrame, flow: str | None = None):
    """Latest year vs the previous year over the SAME months | آخر سنة مقابل السنة السابقة لنفس الأشهر.

    Returns (growth %, current year, previous year, current value, previous value).
    """
    ys = years_in(df)
    if not ys or df.empty:
        return float("nan"), None, None, 0.0, 0.0
    cur_y = ys[-1]
    months = df.loc[df["Trade_Year"] == cur_y, "Trade_Month"].dropna().unique()
    d = flow_data(df, flow) if flow else df
    cur = safe_sum(d[(d["Trade_Year"] == cur_y) & d["Trade_Month"].isin(months)], "primaryValue")
    prev = safe_sum(d[(d["Trade_Year"] == cur_y - 1) & d["Trade_Month"].isin(months)], "primaryValue")
    return pct_change(cur, prev), cur_y, cur_y - 1, cur, prev


def mom_last(df: pd.DataFrame, flow: str | None = None):
    """Last month vs the previous month in the selection | آخر شهر مقابل الشهر السابق."""
    s = monthly_series(df, flow)
    if len(s) < 2:
        return float("nan"), None
    return pct_change(s.iloc[-1], s.iloc[-2]), s.index[-1]


def growth_text(g: float, cur_y, prev_y) -> str:
    return f"vs {prev_y} (same months)" if cur_y else "needs two years"


def top_table(d: pd.DataFrame, dim: str, n: int = 5) -> pd.DataFrame:
    """Top n by value with net weight (comparable unit) | أعلى n بالقيمة مع الوزن الصافي."""
    if d.empty or not {dim, "primaryValue"}.issubset(d.columns):
        return pd.DataFrame(columns=[dim, "Value", "Weight"])
    g = d.groupby(dim).agg(Value=("primaryValue", "sum"), Weight=("netWgt", "sum") if "netWgt" in d else ("primaryValue", "size"))
    g = g.sort_values("Value", ascending=False).head(n).reset_index()
    if "netWgt" not in d:
        g["Weight"] = np.nan
    return g


def product_names(d: pd.DataFrame, codes) -> list[str]:
    """Readable product names for HS codes | أسماء المنتجات."""
    if "Category_Name" not in d:
        return [str(c) for c in codes]
    desc = d.drop_duplicates("Category_Id").set_index("Category_Id")["Category_Name"]
    return [f"{desc.get(c, '')}".strip()[:34] or str(c) for c in codes]


def weight_hint(w) -> str:
    return f"Net weight: {compact(w)} kg" if pd.notna(w) and w else ""


def empty_growth() -> pd.DataFrame:
    """Typed empty growth table | جدول نمو فارغ بأنواع صحيحة."""
    return pd.DataFrame({"Country": pd.Series(dtype=str), "Current": pd.Series(dtype=float),
                         "Previous": pd.Series(dtype=float), "Growth": pd.Series(dtype=float)})


def country_growth(df: pd.DataFrame, flow: str, min_base_share: float = .001) -> pd.DataFrame:
    """Growth by partner, latest year vs previous (same months). Partners whose base is below
    0.1% of the flow total are excluded to avoid meaningless percentages.
    نمو كل دولة؛ تُستبعد الدول ذات الأساس الأقل من 0.1% لتفادي نسب مضللة."""
    ys = years_in(df)
    d = flow_data(df, flow) if flow else df
    if len(ys) < 2 or d.empty or "partnerDesc" not in d:
        return empty_growth()
    cur_y = ys[-1]
    months = df.loc[df["Trade_Year"] == cur_y, "Trade_Month"].dropna().unique()
    d = d[d["Trade_Month"].isin(months)]
    p = d[d["Trade_Year"].isin([cur_y, cur_y - 1])].pivot_table(index="partnerDesc", columns="Trade_Year", values="primaryValue",
                                                                aggfunc="sum", fill_value=0)
    if cur_y not in p.columns or (cur_y - 1) not in p.columns:
        return empty_growth()
    out = pd.DataFrame({"Country": p.index, "Current": p[cur_y].values, "Previous": p[cur_y - 1].values})
    out = out[out["Previous"] >= max(min_base_share * out["Previous"].sum(), 1e-9)]
    out = out[out["Previous"] > 0]
    out["Growth"] = (out["Current"] / out["Previous"] - 1) * 100
    return out.reset_index(drop=True)


def dominant_unit(d: pd.DataFrame):
    """(qty, unit, value in that unit, mixed?) — quantities of different units are never added
    الكمية بوحدة واحدة فقط (الأعلى قيمة)؛ لا يتم جمع وحدات مختلفة."""
    if d.empty or "qty" not in d:
        return np.nan, "", np.nan, False
    if "qtyUnitAbbr" not in d:
        return safe_sum(d, "qty"), "", safe_sum(d, "primaryValue"), False
    g = d.groupby("qtyUnitAbbr", dropna=False).agg(qty=("qty", "sum"), val=("primaryValue", "sum"))
    g = g[g["qty"] > 0]
    if g.empty:
        return np.nan, "", np.nan, False
    unit = g["val"].idxmax()
    return float(g.loc[unit, "qty"]), str(unit), float(g.loc[unit, "val"]), len(g) > 1


def unit_value_table(d: pd.DataFrame) -> pd.DataFrame:
    """Per product: import & export unit value in each flow's main unit; comparable only when the unit matches
    قيمة الوحدة لكل منتج؛ المقارنة فقط عند تطابق الوحدة."""
    need = {"cmdCode", "flowDesc", "qtyUnitAbbr", "qty", "primaryValue"}
    if d.empty or not need.issubset(d.columns):
        return pd.DataFrame()
    g = (d[d["qty"] > 0].groupby(["cmdCode", "flowDesc", "qtyUnitAbbr"]).agg(qty=("qty", "sum"), val=("primaryValue", "sum"))
         .reset_index().sort_values("val", ascending=False).drop_duplicates(["cmdCode", "flowDesc"]))
    g["UV"] = g["val"] / g["qty"]
    imp, exp = g[g["flowDesc"] == "Import"], g[g["flowDesc"] == "Export"]
    m = imp.merge(exp, on="cmdCode", suffixes=("_i", "_e"))
    m = m[m["qtyUnitAbbr_i"] == m["qtyUnitAbbr_e"]].copy()
    m["Unit"] = m["qtyUnitAbbr_i"]
    m["Total"] = m["val_i"] + m["val_e"]
    m = m.rename(columns={"UV_i": "Import UV", "UV_e": "Export UV", "val_i": "Import Value", "val_e": "Export Value"})
    return m[["cmdCode", "Unit", "Import UV", "Export UV", "Import Value", "Export Value", "Total"]]


def fx_frame(df: pd.DataFrame) -> pd.DataFrame | None:
    """Monthly Import/Export/Balance + average USD/EGP rate; None when FX is unavailable
    جدول شهري مع سعر الصرف؛ None لو الصرف غير متاح."""
    if "Exchange_Rate" not in df.columns or df["Exchange_Rate"].notna().sum() == 0 or "Year_Month" not in df.columns:
        return None
    m = pivot_flow(df, "Year_Month")
    m = m.join(df.groupby("Year_Month")["Exchange_Rate"].mean().rename("FX"), how="inner").dropna(subset=["FX"])
    return m if len(m) >= 3 else None




@st.cache_data(show_spinner=False)
def ranked_names(data_dir: str) -> tuple[list[str], list[str]]:
    """(countries, product labels) ordered by total trade value | الدول والمنتجات مرتبة بالقيمة."""
    _, model = prepare_data(data_dir)
    countries = (model.groupby("partnerDesc")["primaryValue"].sum().sort_values(ascending=False).index.astype(str).tolist()
                 if "partnerDesc" in model else [])
    products: list[str] = []
    if "cmdCode" in model:
        totals_ = model.groupby("cmdCode")["primaryValue"].sum().sort_values(ascending=False)
        desc = model.drop_duplicates("cmdCode").set_index("cmdCode")["cmdDesc"] if "cmdDesc" in model else pd.Series(dtype=str)
        products = [f"{c} · {str(desc.get(c, ''))[:60]}" for c in totals_.index]
    return countries, products



# =============================================================================
# 05. FORMATTING & FILTER STATE | التنسيق وحالة الفلاتر
# =============================================================================
VALUE_SYMBOL = "$"
esc = html.escape


def money(value) -> str:
    """$ + K/M/B/T with the sign before the symbol | قيمة بالدولار بصيغة K/M/B."""
    text = compact(value)
    if text == "—":
        return text
    return f"-{VALUE_SYMBOL}{text[1:]}" if text.startswith("-") else f"{VALUE_SYMBOL}{text}"


def egp(value) -> str:
    text = compact(value)
    return text if text == "—" else f"EGP {text}"


def month_label(ym: str | None, compact_year: bool = False) -> str:
    """'2021-03' -> 'Mar 2021' (or 'Mar 21') | تنسيق الشهر."""
    try:
        return f"{MONTH_NAMES[int(ym[5:7]) - 1]} {ym[2:4] if compact_year else ym[:4]}"
    except (TypeError, ValueError, IndexError):
        return str(ym)


def short(text, n: int = 26) -> str:
    text = str(text)
    return text if len(text) <= n else text[: n - 1].rstrip() + "…"


def tone_of(x) -> float | None:
    return x if isinstance(x, (int, float, np.floating)) and np.isfinite(x) else None


from dataclasses import dataclass  # noqa: E402


@dataclass(frozen=True)
class Flt:
    """Global filter selection (hashable cache key) | اختيار الفلاتر."""
    years: tuple = ()
    lo: str | None = None
    hi: str | None = None
    countries: tuple = ()
    products: tuple = ()

    @property
    def active(self) -> bool:
        return bool(self.years or self.lo or self.hi or self.countries or self.products)


def apply_filters(model: pd.DataFrame, f: Flt) -> pd.DataFrame:
    """Combine every active filter with AND; no active filter -> the untouched model (no copy, no dropped rows)."""
    mask = None

    def both(m, cond):
        return cond if m is None else (m & cond)

    if f.years and "Trade_Year" in model:
        mask = both(mask, model["Trade_Year"].isin(list(f.years)))
    if f.lo and f.hi and "Year_Month" in model:
        mask = both(mask, model["Year_Month"].between(f.lo, f.hi))
    if f.countries and "partnerDesc" in model:
        mask = both(mask, model["partnerDesc"].astype(str).isin(list(f.countries)))
    if f.products and "cmdCode" in model:
        mask = both(mask, model["cmdCode"].astype(str).isin(list(f.products)))
    return model if mask is None else model[mask]


class View:
    """Filtered data + lazily computed, memoised aggregates (each is computed once per filter set).
    بيانات مفلترة مع تجميعات تُحسب مرة واحدة لكل اختيار فلاتر."""

    def __init__(self, df: pd.DataFrame):
        self.df = df

    @cached_property
    def imp_df(self) -> pd.DataFrame:
        return flow_data(self.df, "Import")

    @cached_property
    def exp_df(self) -> pd.DataFrame:
        return flow_data(self.df, "Export")

    @cached_property
    def totals(self) -> tuple[float, float]:
        return totals(self.df)

    @cached_property
    def annual(self) -> pd.DataFrame:
        p = pivot_flow(self.df, "Trade_Year")
        return p[(p["Import"] > 0) | (p["Export"] > 0)] if not p.empty else p

    @cached_property
    def by_month(self) -> pd.DataFrame:
        p = pivot_flow(self.df, "Trade_Month")
        return p.reindex(range(1, 13), fill_value=0.0) if not p.empty else p

    @cached_property
    def monthly(self) -> dict[str, pd.Series]:
        return {"Import": monthly_series(self.df, "Import"), "Export": monthly_series(self.df, "Export")}

    @cached_property
    def ctable(self) -> pd.DataFrame:
        return country_table(self.df)

    @cached_property
    def pm(self) -> pd.DataFrame:
        return product_matrix(self.df)

    @cached_property
    def fx(self):
        return fx_frame(self.df)

    @cached_property
    def growth(self) -> dict[str, pd.DataFrame]:
        return {"Import": country_growth(self.df, "Import"), "Export": country_growth(self.df, "Export"),
                "Total": country_growth(self.df, None) if len(self.df) else empty_growth()}

    def composition(self, flow: str | None, n: int = 5):
        """(labels, values, basis) — share by category (fallback: product) | التركيب حسب الفئة."""
        d = flow_data(self.df, flow) if flow else self.df
        dim, names = ("Category_Name", None) if "Category_Name" in d.columns and d["Category_Name"].notna().any() else ("cmdCode", "product")
        if d.empty or dim not in d.columns:
            return [], [], ""
        s = d.groupby(dim)["primaryValue"].sum().sort_values(ascending=False)
        s = s[s > 0]
        top = s.head(n)
        labels = [short(x, 24) for x in (product_names(d, top.index) if names else top.index.astype(str))]
        values = top.values.tolist()
        rest = float(s.iloc[n:].sum())
        if rest > 0:
            labels.append("Others")
            values.append(rest)
        return labels, values, ("Category" if not names else "Product")

    def pairs(self, dim: str, n: int = 6) -> pd.DataFrame:
        """Top n of a dimension by total trade with Import/Export columns | أعلى n مع الاستيراد والتصدير."""
        p = pivot_flow(self.df, dim)
        return p.sort_values("Total", ascending=False).head(n) if not p.empty else p


@st.cache_resource(show_spinner=False, max_entries=32)
def get_view(data_dir: str, key: tuple) -> View:
    """One memoised View per filter combination (shared, read-only) | View واحد لكل اختيار فلاتر."""
    _, model = prepare_data(data_dir)
    years, lo, hi, countries, products = key
    return View(apply_filters(model, Flt(years, lo, hi, countries, products)))


# =============================================================================
# 06. UI COMPONENTS | مكونات الواجهة
# =============================================================================
def kpi_cards(items: list[tuple]):
    """Five KPI cards in one row. item = (icon, label, value, note, tone_number) | صف كروت المؤشرات."""
    with st.container(key="kpis"):
        for col, (icon, label, value, note, tone) in zip(st.columns(len(items), gap="small"), items):
            n = len(str(value)); size = "xs" if n > 17 else "sm" if n > 13 else "ms" if n > 10 else "md" if n > 8 else "lg" if n > 7 else ""
            cls = "" if tone is None or not np.isfinite(tone) or tone == 0 else ("up" if tone > 0 else "down")
            arrow = "" if not cls else ("▲ " if cls == "up" else "▼ ")
            with col:
                st.html(f'<div class="kpi"><div class="ki">{icon}</div><div class="kt"><div class="kl">{esc(label)}</div>'
                        f'<div class="kv {size}">{esc(str(value))}</div><div class="kd {cls}">{arrow}{esc(note or " ")}</div></div></div>')


@contextmanager
def card(key: str, title: str, sub: str | None = None):
    """Rounded white card; its height is declared in the page geometry | كارد بعنوان."""
    with st.container(key=f"c_{key}"):
        st.html(f'<div class="ct">{esc(title)}</div>' + (f'<div class="cs">{esc(sub)}</div>' if sub else ""))
        yield


def show(fig: go.Figure, key: str):
    st.plotly_chart(fig, key=f"pc_{key}", height="stretch", theme=None, config={"displayModeBar": False, "responsive": True})


def bullets(items: list[str], cls: str = "ins-list"):
    body = "".join(f"<li>{esc(i)}</li>" for i in items) or "<li>Not enough data in the current selection.</li>"
    st.html(f'<ul class="{cls}">{body}</ul>')


def growth_note(g: float, prev_year) -> str:
    return f"{pct_text(g)} vs {prev_year}" if prev_year and np.isfinite(g) else "needs two years"


# =============================================================================
# 07. FIGURES | الرسوم — one consistent Plotly style for every chart
# =============================================================================
def _c(key: str) -> str:
    return COLORS[key]


def style_figure(fig: go.Figure, legend: bool = True, value_axis: str = "y") -> go.Figure:
    fig.update_layout(
        template="plotly_white", autosize=True, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color=_c("ink"), size=12), margin=dict(l=4, r=8, t=30 if legend else 6, b=4),
        showlegend=legend, bargap=0.28,
        legend=dict(orientation="h", x=0, y=1.0, yanchor="bottom", xanchor="left", font=dict(size=12), bgcolor="rgba(0,0,0,0)", itemsizing="constant"),
        hoverlabel=dict(bgcolor="#FFFFFF", bordercolor=_c("card_gray"), font=dict(color=_c("ink"), size=12, family=FONT)),
    )
    ax = dict(automargin=True, tickfont=dict(size=11, color=_c("ink_soft")), linecolor=_c("card_gray"))
    fig.update_xaxes(showgrid=False, zeroline=False, **ax)
    fig.update_yaxes(showgrid=True, gridcolor=_c("grid"), zeroline=False, **ax)
    if value_axis == "y":
        fig.update_yaxes(exponentformat="B")
    else:  # horizontal bars: values on x
        fig.update_xaxes(showgrid=True, gridcolor=_c("grid"), exponentformat="B")
        fig.update_yaxes(showgrid=False)
    return fig


def empty_figure(message: str = "No data for the selected filters.") -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=message, x=.5, y=.5, xref="paper", yref="paper", showarrow=False, font=dict(color=_c("muted"), size=13))
    fig.update_layout(xaxis=dict(visible=False), yaxis=dict(visible=False))
    return style_figure(fig, legend=False)


def _vh(name: str) -> str:
    return "<b>%{x}</b><br>" + name + ": " + VALUE_SYMBOL + "%{y:,.0f}<extra></extra>"


def fig_clustered_months(by_month: pd.DataFrame) -> go.Figure:
    if by_month.empty or (by_month[["Import", "Export"]].to_numpy() == 0).all():
        return empty_figure()
    x = MONTH_NAMES
    fig = go.Figure()
    fig.add_trace(go.Bar(x=x, y=by_month["Import"].values, name="Imports", marker=dict(color=_c("import"), cornerradius=6), hovertemplate=_vh("Imports")))
    fig.add_trace(go.Bar(x=x, y=by_month["Export"].values, name="Exports", marker=dict(color=_c("export"), cornerradius=6), hovertemplate=_vh("Exports")))
    fig.update_layout(barmode="group", bargap=0.22, bargroupgap=0.06)
    return style_figure(fig)


def fig_monthly_bars(s: pd.Series, flow: str) -> go.Figure:
    if s.empty or float(s.sum()) <= 0:
        return empty_figure()
    color = _c("import") if flow == "Import" else _c("export")
    label = "Imports" if flow == "Import" else "Exports"
    x = pd.to_datetime(s.index.astype(str) + "-01")
    fig = go.Figure(go.Bar(x=x, y=s.values, name=label, marker=dict(color=color, cornerradius=3),
                           hovertemplate="<b>%{x|%b %Y}</b><br>" + label + ": " + VALUE_SYMBOL + "%{y:,.0f}<extra></extra>"))
    fig.update_layout(bargap=0.18)
    fig.update_xaxes(tickformat="%b\n%Y", nticks=7)
    return style_figure(fig, legend=False)


def fig_lines_years(years, series: dict[str, tuple], yfmt: str | None = None, suffix: str = "", legend: bool = True, unit: str = VALUE_SYMBOL) -> go.Figure:
    """Annual line chart with visible markers (PDF style); series = {name: (values, color)}."""
    years = [str(int(y)) for y in years]
    if not years:
        return empty_figure()
    fig = go.Figure()
    for name, (vals, color) in series.items():
        fig.add_trace(go.Scatter(x=years, y=list(vals), name=name, mode="lines+markers", line=dict(color=color, width=4),
                                 marker=dict(size=11, color=color, line=dict(color="#FFFFFF", width=2)),
                                 hovertemplate="<b>%{x}</b><br>" + name + ": " + unit + "%{y:,.2f}" + suffix + "<extra></extra>" if yfmt == "2f"
                                 else "<b>%{x}</b><br>" + name + ": " + unit + "%{y:,.0f}" + suffix + "<extra></extra>"))
    fig.update_xaxes(type="category")
    fig.update_yaxes(rangemode="tozero")
    return style_figure(fig, legend=legend and len(series) > 1)


def fig_donut(labels, values, center: str, colors: list[str] | None = None, legend_bottom: bool = False) -> go.Figure:
    if not len(labels) or sum(values) <= 0:
        return empty_figure()
    colors = colors or DONUT_COLORS
    fig = go.Figure(go.Pie(
        labels=labels, values=values, hole=.6, sort=False, direction="clockwise",
        marker=dict(colors=colors[:len(labels)], line=dict(color="#FFFFFF", width=2)),
        textinfo="percent", textposition="inside", insidetextorientation="horizontal", textfont=dict(size=12, color=_c("ink")),
        domain=dict(x=[0, 1], y=[.2, 1]) if legend_bottom else dict(x=[0, .6], y=[0, 1]),
        hovertemplate="<b>%{label}</b><br>" + VALUE_SYMBOL + "%{value:,.0f} (%{percent})<extra></extra>"))
    fig.add_annotation(text=center, x=.5 if legend_bottom else .3, y=.6 if legend_bottom else .5, xref="paper", yref="paper", showarrow=False,
                       font=dict(size=14, color=_c("ink")), align="center")
    fig.update_layout(legend=dict(orientation="h" if legend_bottom else "v", x=0.5 if legend_bottom else 1.0, xanchor="center" if legend_bottom else "right",
                                  y=0 if legend_bottom else .5, yanchor="bottom" if legend_bottom else "middle", font=dict(size=11)))
    return style_figure(fig, legend=True).update_layout(margin=dict(l=2, r=2, t=4, b=2))


def fig_hbar(labels, values, color: str, extra=None) -> go.Figure:
    """Single-series horizontal ranking bar (largest on top)."""
    labels, values = list(labels), list(values)
    if not labels:
        return empty_figure()
    fig = go.Figure(go.Bar(
        x=values, y=[short(l, 26) for l in labels], orientation="h", marker=dict(color=color, cornerradius=6),
        text=[money(v) for v in values], textposition="outside", cliponaxis=False, textfont=dict(size=11),
        customdata=[[str(l), (extra[i] if extra else "")] for i, l in enumerate(labels)],
        hovertemplate="<b>%{customdata[0]}</b><br>Value: " + VALUE_SYMBOL + "%{x:,.0f}<br>%{customdata[1]}<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    if max(values) > 0:
        fig.update_xaxes(range=[0, max(values) * 1.38])
    return style_figure(fig, legend=False, value_axis="x").update_layout(bargap=0.3)


def fig_hbar_pairs(labels, imp, exp) -> go.Figure:
    """Grouped horizontal bars Imports (orange) vs Exports (blue), like the tall chart in the PDF."""
    labels = list(labels)
    if not labels:
        return empty_figure()
    cd = [str(l) for l in labels]
    ylab = [short(l, 24) for l in labels]
    fig = go.Figure()
    fig.add_trace(go.Bar(y=ylab, x=list(imp), name="Imports", orientation="h", marker=dict(color=_c("import"), cornerradius=5), customdata=cd,
                         hovertemplate="<b>%{customdata}</b><br>Imports: " + VALUE_SYMBOL + "%{x:,.0f}<extra></extra>"))
    fig.add_trace(go.Bar(y=ylab, x=list(exp), name="Exports", orientation="h", marker=dict(color=_c("export"), cornerradius=5), customdata=cd,
                         hovertemplate="<b>%{customdata}</b><br>Exports: " + VALUE_SYMBOL + "%{x:,.0f}<extra></extra>"))
    fig.update_layout(barmode="group", bargap=0.28, bargroupgap=0.08)
    fig.update_yaxes(autorange="reversed")
    return style_figure(fig, legend=True, value_axis="x")


_MAP_SCALES = {
    "Import": [[0, "#FBE6CB"], [.5, "#DA8C3E"], [1, "#8F4C0C"]],
    "Export": [[0, "#D3EAF7"], [.5, "#1D90CF"], [1, "#0B4F7C"]],
    "Total": [[0, "#DCE3EA"], [.5, "#5E86A6"], [1, "#001C30"]],
}


def fig_map(t: pd.DataFrame, metric: str) -> go.Figure:
    """World choropleth: Import = orange, Export = blue (PDF); Egypt marked in navy | خريطة العالم."""
    if t.empty or "ISO" not in t.columns:
        return empty_figure("Partner ISO3 codes are unavailable.")
    valid = t["ISO"].astype(str).str.fullmatch(r"[A-Z]{3}", na=False) & (t[metric] > 0)
    skipped = int(((t[metric] > 0) & ~valid).sum())
    t = t[valid]
    if t.empty:
        return empty_figure("No valid ISO3 country codes in the selection.")
    z = t[metric]
    share = z / z.sum() * 100
    custom = np.column_stack([z.map(money), share.map(lambda v: pct_text(v, False)), t["Products"].map(lambda v: f"{int(v):,}")])
    fig = go.Figure()
    fig.add_trace(go.Choropleth(
        locations=t["ISO"], z=z, text=t["Country"], customdata=custom, colorscale=_MAP_SCALES[metric],
        marker_line_color="#FFFFFF", marker_line_width=.6, showscale=bool(z.max() - z.min() > 0.02 * z.max()),
        colorbar=dict(thickness=9, len=.5, x=.015, xanchor="left", y=.3, tickfont=dict(size=10, color=_c("ink_soft")), exponentformat="B", outlinewidth=0),
        hovertemplate="<b>%{text}</b><br>Value: %{customdata[0]}<br>Share: %{customdata[1]}<br>Products: %{customdata[2]}<extra></extra>"))
    fig.add_trace(go.Choropleth(locations=["EGY"], z=[1], showscale=False, colorscale=[[0, _c("ink")], [1, _c("ink")]], text=["Egypt (reporter)"],
                                hovertemplate="<b>%{text}</b><extra></extra>", marker_line_color="#FFFFFF", marker_line_width=.6))
    fig.update_geos(showframe=False, showcoastlines=False, projection_type="natural earth", bgcolor="rgba(0,0,0,0)", showland=True, landcolor="#E7ECF0",
                    showcountries=True, countrycolor="#FFFFFF", countrywidth=.5, showocean=False, showlakes=False, lataxis_range=[-57, 84], lonaxis_range=[-168, 190])
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0))
    if skipped:
        fig.add_annotation(text=f"{skipped} partner(s) without a valid ISO3 code are not drawn", x=1, y=0, xref="paper", yref="paper", xanchor="right",
                           yanchor="bottom", showarrow=False, font=dict(size=10, color=_c("muted")))
    return style_figure(fig, legend=False)


def fig_balance(ct: pd.DataFrame, n: int = 5) -> go.Figure:
    """Trade balance (Exports − Imports): largest surpluses (blue) and deficits (orange)."""
    if ct.empty:
        return empty_figure()
    ct = ct[(ct["Import"] > 0) | (ct["Export"] > 0)]
    sur, defi = ct[ct["Balance"] > 0].nlargest(n, "Balance"), ct[ct["Balance"] < 0].nsmallest(n, "Balance")
    d = pd.concat([sur, defi]).sort_values("Balance", ascending=False)
    if d.empty:
        return empty_figure()
    fig = go.Figure(go.Bar(
        x=d["Balance"].values, y=[short(c, 22) for c in d["Country"]], orientation="h",
        marker=dict(color=[_c("export") if b > 0 else _c("import") for b in d["Balance"]], cornerradius=5),
        customdata=np.column_stack([d["Country"], d["Import"].map(money), d["Export"].map(money)]),
        hovertemplate="<b>%{customdata[0]}</b><br>Balance: " + VALUE_SYMBOL + "%{x:,.0f}<br>Imports: %{customdata[1]}<br>Exports: %{customdata[2]}<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    fig.add_vline(x=0, line_color=_c("ink_soft"), line_width=1)
    return style_figure(fig, legend=False, value_axis="x").update_layout(bargap=0.25)


def fig_movers(gi: pd.DataFrame, ge: pd.DataFrame, n: int = 5) -> go.Figure:
    """Fastest growing import (orange) and export (blue) partners, latest year vs previous (same months)."""
    rows = []
    if len(gi):
        rows += [(r.Country, r.Growth, "Imports") for r in gi.nlargest(n, "Growth").itertuples()]
    if len(ge):
        rows += [(r.Country, r.Growth, "Exports") for r in ge.nlargest(n, "Growth").itertuples()]
    if not rows:
        return empty_figure("Needs at least two years of data.")
    d = pd.DataFrame(rows, columns=["Country", "Growth", "Flow"])
    fig = go.Figure()
    for flow, color in (("Imports", _c("import")), ("Exports", _c("export"))):
        s = d[d["Flow"] == flow].sort_values("Growth", ascending=False)
        if s.empty:
            continue
        fig.add_trace(go.Bar(x=s["Growth"], y=[short(c, 20) + " " for c in s["Country"]], orientation="h", name=flow, marker=dict(color=color, cornerradius=5),
                             customdata=s["Country"], hovertemplate="<b>%{customdata}</b><br>" + flow + " growth: %{x:+.1f}%<extra></extra>"))
    fig.update_yaxes(autorange="reversed", categoryorder="trace")
    fig.update_xaxes(ticksuffix="%", exponentformat="none")
    return style_figure(fig, legend=True, value_axis="x").update_layout(bargap=0.25)


def fig_fx_main(m: pd.DataFrame, infl: pd.Series | None) -> go.Figure:
    """Main exchange-rate trend (monthly, markers) with inflation on the right axis when available."""
    x = pd.to_datetime(m.index.astype(str) + "-01")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=m["FX"], name="USD/EGP", mode="lines+markers", line=dict(color=_c("fx"), width=4),
                             marker=dict(size=7, color=_c("fx"), line=dict(color="#fff", width=1.5)),
                             hovertemplate="<b>%{x|%b %Y}</b><br>EGP per USD: %{y:,.2f}<extra></extra>"))
    if infl is not None and infl.notna().any():
        fig.add_trace(go.Scatter(x=x, y=infl.reindex(m.index).values, name="Inflation rate (right axis)", mode="lines", yaxis="y2",
                                 line=dict(color=_c("ink_soft"), width=2.4, dash="dot"), hovertemplate="<b>%{x|%b %Y}</b><br>Inflation: %{y:,.2f}<extra></extra>"))
        fig.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False, tickfont=dict(size=11, color=_c("ink_soft")), automargin=True))
    fig.update_xaxes(tickformat="%b\n%Y", nticks=7)
    fig.update_yaxes(exponentformat="none", title=dict(text="EGP / USD", font=dict(size=11)))
    return style_figure(fig)


def fig_fx_trade(m: pd.DataFrame) -> go.Figure:
    x = pd.to_datetime(m.index.astype(str) + "-01")
    fig = go.Figure()
    fig.add_trace(go.Scatter(x=x, y=m["Import"], name="Imports", mode="lines", line=dict(color=_c("import"), width=3),
                             hovertemplate="<b>%{x|%b %Y}</b><br>Imports: " + VALUE_SYMBOL + "%{y:,.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=x, y=m["Export"], name="Exports", mode="lines", line=dict(color=_c("export_line"), width=3),
                             hovertemplate="<b>%{x|%b %Y}</b><br>Exports: " + VALUE_SYMBOL + "%{y:,.0f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=x, y=m["FX"], name="USD/EGP (right)", mode="lines", yaxis="y2", line=dict(color=_c("fx"), width=2.6, dash="dot"),
                             hovertemplate="<b>%{x|%b %Y}</b><br>EGP per USD: %{y:,.2f}<extra></extra>"))
    fig.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False, tickfont=dict(size=11, color=_c("fx")), automargin=True))
    fig.update_xaxes(tickformat="%b\n%Y", nticks=5)
    return style_figure(fig)


def fig_fx_annual(fx_y: pd.Series, infl_y: pd.Series | None) -> go.Figure:
    """Annual average exchange rate (bars + % change) with annual inflation when available."""
    ch = fx_y.pct_change() * 100
    fig = go.Figure(go.Bar(x=list(fx_y.index), y=list(fx_y.values), name="Avg USD/EGP", marker=dict(color=_c("fx"), cornerradius=6),
                           text=["" if pd.isna(v) else pct_text(v) for v in ch], textposition="outside", cliponaxis=False, textfont=dict(size=11),
                           hovertemplate="<b>%{x}</b><br>Average EGP per USD: %{y:,.2f}<extra></extra>"))
    if infl_y is not None and infl_y.notna().any():
        fig.add_trace(go.Scatter(x=list(infl_y.index), y=list(infl_y.values), name="Inflation (right)", yaxis="y2", mode="lines+markers",
                                 line=dict(color=_c("ink_soft"), width=3), marker=dict(size=8), hovertemplate="<b>%{x}</b><br>Inflation: %{y:,.2f}<extra></extra>"))
        fig.update_layout(yaxis2=dict(overlaying="y", side="right", showgrid=False, tickfont=dict(size=11, color=_c("ink_soft")), automargin=True, rangemode="tozero"))
    fig.update_yaxes(exponentformat="none", range=[0, float(fx_y.max()) * 1.25])
    fig.update_xaxes(type="category")
    return style_figure(fig)


def fig_fx_scatter(chg: pd.DataFrame) -> tuple[go.Figure, str]:
    """Monthly % change of FX vs Imports/Exports (association only) | العلاقة الشهرية."""
    fig, parts = go.Figure(), []
    for flow, color, name in (("Import", _c("import"), "Imports"), ("Export", _c("export_line"), "Exports")):
        pair = chg[["FX", flow]].dropna()
        if len(pair) < 5:
            continue
        r = pair["FX"].corr(pair[flow])
        parts.append(f"{name} r {r:+.2f}")
        fig.add_trace(go.Scatter(x=list(pair["FX"]), y=list(pair[flow]), mode="markers", name=name, marker=dict(color=color, size=8, opacity=.75),
                                 hovertemplate="FX %{x:+.1f}%<br>" + name + " %{y:+.1f}%<extra></extra>"))
    if not parts:
        return empty_figure("Not enough monthly observations."), ""
    fig.update_xaxes(title=dict(text="Monthly FX change", font=dict(size=11)), ticksuffix="%", showgrid=True, gridcolor=_c("grid"))
    fig.update_yaxes(title=dict(text="Monthly trade change", font=dict(size=11)), ticksuffix="%", exponentformat="none")
    return style_figure(fig), " · ".join(parts)



# =============================================================================
# 08. NAVIGATION, HEADER & GLOBAL FILTERS | التنقل والعنوان والفلاتر
# =============================================================================
PAGES = ["Overview", "Import", "Export", "Countries", "Products", "Exchange Rate"]
ALL_PAGES = ["Introduction"] + PAGES
PAGE_SUB = {
    "Overview": "Executive Overview", "Import": "Import Analysis", "Export": "Export Analysis",
    "Countries": "Trading Partners", "Products": "Products & HS Codes", "Exchange Rate": "Exchange Rate Impact",
}
FILTER_KEYS = ["flt_year", "flt_from", "flt_to", "flt_country", "flt_product"]

# Card heights (design px) per page. Rows are 24px apart; every layout adds up to the 741px body.
GEOMETRY: dict[str, dict[str, int]] = {
    "Overview": {"ov_months": 372, "ov_mix": 372, "ov_annual": 345, "ov_partners": 358, "ov_products": 359},
    "Import": {"fl_monthly": 372, "fl_map": 372, "fl_annual": 345, "fl_mix": 345, "fl_top": 345},
    "Export": {"fl_monthly": 372, "fl_map": 372, "fl_annual": 345, "fl_mix": 345, "fl_top": 345},
    "Countries": {"ct_bars": 372, "ct_map": 372, "ct_annual": 345, "ct_ins": 345, "ct_bal": 345, "ct_mov": 345},
    "Products": {"pr_map": 400, "pr_imp": 317, "pr_exp": 317, "pr_opp": 317, "pr_t1": 231, "pr_t2": 231, "pr_t3": 231},
    "Exchange Rate": {"fx_main": 380, "fx_trade": 380, "fx_annual": 380, "fx_scatter": 380, "fx_rec": 337},
}


def go_to(page: str):
    st.session_state["page"] = page


def reset_filters():
    """Restore the default view: clear every filter widget | مسح كل الفلاتر."""
    for key in FILTER_KEYS:
        st.session_state.pop(key, None)


def _label(prefix: str, picked: list, none_text: str = "All") -> str:
    if not picked:
        return f"{prefix}: {none_text}"
    if len(picked) == 1:
        return f"{prefix}: {picked[0]}"
    return f"{prefix}: {picked[0]} +{len(picked) - 1}"


def render_header(page: str, model: pd.DataFrame) -> Flt:
    """Title + four filters + reset; returns the active Flt | العنوان والفلاتر الأربعة."""
    ss = st.session_state
    ys = years_in(model)
    months = sorted(model["Year_Month"].dropna().unique()) if "Year_Month" in model else []
    countries, products = ranked_names(str(DATA_DIR))
    prod_codes = {p.split(" · ")[0] for p in products}

    # Drop stale selections that no longer exist in the data (e.g. after the CSVs change).
    for key, valid in (("flt_year", set(ys)), ("flt_country", set(countries)), ("flt_product", set(products))):
        if key in ss:
            ss[key] = [x for x in ss[key] if x in valid]
    lo_s, hi_s = ss.get("flt_from"), ss.get("flt_to")
    period_on = bool(months and lo_s and hi_s and not (min(lo_s, hi_s) == months[0] and max(lo_s, hi_s) == months[-1]))

    with st.container(key="hdr"):
        cols = st.columns([1.12, 1, 1, 1, 1, .46], gap="small", vertical_alignment="center")
        with cols[0]:
            st.html(f'<div class="htitle">{PROJECT_SHORT}</div><div class="hsub">{esc(PAGE_SUB[page])}</div>')
        with cols[1]:
            picked = sorted(ss.get("flt_year", []))
            with st.popover(_label("Year", picked), width="stretch"):
                st.multiselect("Year", ys, key="flt_year", placeholder="All years")
        with cols[2]:
            lab = f"Period: {month_label(min(lo_s, hi_s), True)} → {month_label(max(lo_s, hi_s), True)}" if period_on else "Period: All"
            with st.popover(lab, width="stretch"):
                if months:
                    st.selectbox("From", months, index=0, key="flt_from", format_func=month_label)
                    st.selectbox("To", months, index=len(months) - 1, key="flt_to", format_func=month_label)
                else:
                    st.caption("No valid trade dates in the data.")
        with cols[3]:
            with st.popover(_label("Country", ss.get("flt_country", [])), width="stretch"):
                st.multiselect("Country (partner)", countries, key="flt_country", placeholder="All countries")
        with cols[4]:
            lab_p = _label("Product", [p.split(" · ")[0] for p in ss.get("flt_product", [])])
            with st.popover(lab_p, width="stretch"):
                st.multiselect("Product (HS code · description)", products, key="flt_product", placeholder="All products — search by HS code or name")
        with cols[5]:
            st.button("↺ Reset", key="reset_all", on_click=reset_filters, width="stretch")

    lo, hi = ss.get("flt_from"), ss.get("flt_to")
    if lo and hi and months:
        lo, hi = sorted([lo, hi])
        if lo == months[0] and hi == months[-1]:
            lo = hi = None
    else:
        lo = hi = None
    codes = tuple(c for c in (p.split(" · ")[0] for p in ss.get("flt_product", [])) if c in prod_codes)
    return Flt(tuple(sorted(ss.get("flt_year", []))), lo, hi, tuple(ss.get("flt_country", [])), codes)


def render_nav(active: str, data_ready: bool):
    """Left navigation panel: logo + page buttons (active page highlighted) | القائمة اليسرى."""
    with st.container(key="nav"):
        logo = asset_uri("logo_egytrade.png")
        img = f'<img src="{logo}" alt="">' if logo else ""
        st.html(f'<div class="brand">{img}<span>{PROJECT_SHORT}</span></div>')
        for p in PAGES:
            st.button(p, key=f"nav_{p}", on_click=go_to, args=(p,), type="primary" if p == active else "secondary", width="stretch")
        with st.container(key="nav_bottom"):
            st.button("Introduction", key="nav_Introduction", on_click=go_to, args=("Introduction",), width="stretch")
            with st.popover("Data quality", width="stretch"):
                st.caption(f"Source: {DATA_SOURCE}\n\nPeriod: {STUDY_PERIOD}\n\nValues: {VALUE_UNIT}\n\nFolder: {DATA_DIR}")
                if data_ready:
                    miss = TABLES.get("_missing", [])
                    if len(miss):
                        st.warning("Not found in the data folder: " + ", ".join(miss["file"]))
                    st.dataframe(quality_report(str(DATA_DIR)), hide_index=True, width="stretch", height=330)


# =============================================================================
# 09. PAGE 2 — OVERVIEW | النظرة العامة
# =============================================================================
def render_overview(v: View):
    df = v.df
    imp, exp = v.totals
    g_t, _, y_prev, _, _ = yoy_like_for_like(df, None)
    g_i = yoy_like_for_like(df, "Import")[0]
    g_e, _, _, _, exp_prev = yoy_like_for_like(df, "Export")
    imp_prev = yoy_like_for_like(df, "Import")[4]
    cov = exp / imp * 100 if imp else np.nan
    cov_prev = exp_prev / imp_prev * 100 if imp_prev else np.nan
    cov_note = f"{cov - cov_prev:+.1f} pp vs {y_prev}" if np.isfinite(cov) and np.isfinite(cov_prev) else "Exports ÷ Imports"
    bal = exp - imp
    kpi_cards([
        ("⇄", "Total Trade Value", money(imp + exp), growth_note(g_t, y_prev), tone_of(g_t)),
        ("↓", "Total Imports", money(imp), growth_note(g_i, y_prev), tone_of(g_i)),
        ("↑", "Total Exports", money(exp), growth_note(g_e, y_prev), tone_of(g_e)),
        ("±", "Trade Deficit" if bal < 0 else "Trade Surplus", money(bal), "Exports − Imports", bal),
        ("%", "Export Coverage Ratio", pct_text(cov, False), cov_note, (cov - cov_prev) if np.isfinite(cov) and np.isfinite(cov_prev) else None),
    ])
    with st.container(key="body"):
        left, right = st.columns([1074, 440], gap="small")
        with left:
            a, b = st.columns([690, 360], gap="small")
            with a:
                with card("ov_months", "Imports vs Exports by Month", "Total value by calendar month, selected period"):
                    show(fig_clustered_months(v.by_month), "ov_months")
            with b:
                with card("ov_mix", "Trade Composition", "Share of total trade value"):
                    tot = imp + exp
                    show(fig_donut(["Imports", "Exports"], [imp, exp], f"<b>{compact(tot)}</b><br>total trade" if tot else "", [_c("import"), _c("export")], legend_bottom=True) if tot > 0
                         else empty_figure(), "ov_mix")
            with card("ov_annual", "Annual Imports vs Exports Trend", "Total value per year"):
                an = v.annual
                show(fig_lines_years(an.index, {"Imports": (an["Import"].values, _c("import")), "Exports": (an["Export"].values, _c("export_line"))}) if not an.empty
                     else empty_figure(), "ov_annual")
        with right:
            with card("ov_partners", "Top Trading Partners", "Imports vs Exports · top 6 by total trade"):
                p = v.pairs("partnerDesc", 6)
                show(fig_hbar_pairs(p.index.astype(str), p["Import"], p["Export"]) if not p.empty else empty_figure(), "ov_partners")
            with card("ov_products", "Top Traded Products", "Imports vs Exports · top 6 HS products"):
                p = v.pairs("cmdCode", 6)
                show(fig_hbar_pairs(product_names(df, p.index), p["Import"], p["Export"]) if not p.empty else empty_figure(), "ov_products")


# =============================================================================
# 10. PAGES 3 & 4 — IMPORT / EXPORT | الاستيراد والتصدير
# =============================================================================
def render_flow(v: View, flow: str):
    is_imp = flow == "Import"
    word = "Import" if is_imp else "Export"
    d = v.imp_df if is_imp else v.exp_df
    imp, exp = v.totals
    g_y, y_cur, y_prev, _, _ = yoy_like_for_like(v.df, flow)
    g_m, last_m = mom_last(v.df, flow)
    ct = v.ctable
    cp = ct.sort_values(flow, ascending=False) if not ct.empty else ct
    tot = float(cp[flow].sum()) if not ct.empty else 0.0
    top_name = str(cp["Country"].iloc[0]) if tot > 0 else "—"
    top_pct = float(cp[flow].iloc[0]) / tot * 100 if tot > 0 else np.nan
    h = hhi(cp[flow][cp[flow] > 0]) if tot > 0 else np.nan
    level = "high" if h > 2500 else "moderate" if h > 1500 else "low"
    fifth = (("◎", "Import Dependency", pct_text(top_pct, False), f"{short(top_name, 16)} · HHI {h:,.0f}" if np.isfinite(h) else "needs data", None) if is_imp else
             ("%", "Export Coverage", pct_text(exp / imp * 100 if imp else np.nan, False), "Exports ÷ Imports", None))
    kpi_cards([
        ("↓" if is_imp else "↑", f"Total {word} Value", money(safe_sum(d, "primaryValue")), VALUE_UNIT, None),
        ("↗", f"{word} Growth (YoY)", pct_text(g_y), f"MoM {pct_text(g_m)}" if last_m else (f"vs {y_prev} (same months)" if y_cur else "needs two years"), tone_of(g_y)),
        ("▦", f"{word}ed Products", f"{nunique(d, 'cmdCode', 'Item_ID'):,}", "Distinct HS products", None),
        ("🌐", "Import Partners" if is_imp else "Export Destinations", f"{nunique(d, 'partnerDesc', 'Country_ID'):,}", "Distinct countries", None),
        fifth,
    ])
    with st.container(key="body"):
        a, b = st.columns([560, 954], gap="small")
        with a:
            with card("fl_monthly", f"Monthly {word} Value", f"{VALUE_UNIT} per month, selected period"):
                show(fig_monthly_bars(v.monthly[flow], flow), f"{flow}_monthly")
        with b:
            conc = (f"Top {'supplier' if is_imp else 'market'}: {top_name} {top_pct:.1f}% · HHI {h:,.0f} ({level} concentration)" if tot > 0 else "No data")
            with card("fl_map", f"{word} Value by {'Partner' if is_imp else 'Destination'} Country", conc):
                show(fig_map(ct, flow), f"{flow}_map")
        c1, c2, c3 = st.columns([700, 400, 390], gap="small")
        with c1:
            with card("fl_annual", f"Annual {word} Trend", f"Total {word.lower()} value per year"):
                an = v.annual
                color = _c("import") if is_imp else _c("export_line")
                show(fig_lines_years(an.index, {f"{word}s": (an[flow].values, color)}, legend=False) if not an.empty else empty_figure(), f"{flow}_annual")
        with c2:
            labels, values, basis = v.composition(flow, 5)
            with card("fl_mix", f"{word} Composition", f"Share of {word.lower()} value by {basis.lower() or 'category'}"):
                show(fig_donut(labels, values, f"<b>{compact(sum(values))}</b><br>{word.lower()}s") if labels else empty_figure(), f"{flow}_mix")
        with c3:
            tc = top_table(d, "partnerDesc", 6)
            with card("fl_top", f"Top {'Import Partners' if is_imp else 'Export Destinations'}", f"Top 6 by {word.lower()} value"):
                show(fig_hbar(tc["partnerDesc"], tc["Value"], _c("import") if is_imp else _c("export"), [weight_hint(w) for w in tc["Weight"]])
                     if len(tc) else empty_figure(), f"{flow}_top")


# =============================================================================
# 11. PAGE 5 — COUNTRIES | الدول
# =============================================================================
def country_insights(v: View) -> list[str]:
    """Short, data-driven bullets (every number comes from the current selection) | استنتاجات مختصرة."""
    gi, ge, tg = v.growth["Import"], v.growth["Export"], v.growth["Total"]
    ct, items = v.ctable, []

    def lst(frame, n=2):
        return ", ".join(f"{short(r.Country, 16)} {pct_text(r.Growth)}" for r in frame.head(n).itertuples())

    fast_i = gi[gi["Growth"] > 20].nlargest(2, "Growth")
    if len(fast_i):
        items.append("Imports rising fast (>20%): " + lst(fast_i) + ".")
    grow_e = ge[ge["Growth"] > 0].nlargest(2, "Growth")
    if len(grow_e):
        items.append("Exports growing: " + lst(grow_e) + ".")
    fall = tg[tg["Growth"] < -10].nsmallest(2, "Growth") if len(tg) else tg
    if len(fall):
        items.append("Declining trade (< −10%): " + lst(fall) + ".")
    if len(ge) and not ct.empty:
        cand = ge[ge["Growth"] > 0].merge(ct[["Country", "Import", "Export"]], on="Country")
        cand = cand[cand["Import"] > cand["Export"]].assign(Gap=lambda x: x["Import"] - x["Export"]).nlargest(2, "Gap")
        if len(cand):
            items.append("Export potential (inferred: exports growing, imports larger): " + ", ".join(short(c, 16) for c in cand["Country"]) + ".")
    return items[:4]


def render_countries(v: View):
    ct = v.ctable
    has = not ct.empty
    imp_n = int((ct["Import"] > 0).sum()) if has else 0
    exp_n = int((ct["Export"] > 0).sum()) if has else 0
    tot_n = int((ct["Total"] > 0).sum()) if has else 0
    imp, exp = v.totals
    top = ct.sort_values("Total", ascending=False).iloc[0] if has and (ct["Total"] > 0).any() else None
    kpi_cards([
        ("🌐", "Total Trading Partners", f"{tot_n:,}", "Countries with trade", None),
        ("↓", "Import Partners", f"{imp_n:,}", "Import sources", None),
        ("↑", "Export Partners", f"{exp_n:,}", "Export markets", None),
        ("★", "Top Trading Partner", short(top["Country"], 26) if top is not None else "—",
         f"{money(top['Total'])} · {top['Total'] / (imp + exp) * 100:.1f}% of trade" if top is not None and (imp + exp) else "no data", None),
        ("⇄", "Total Trade Value", money(imp + exp), "Imports + Exports", None),
    ])
    with st.container(key="body"):
        a, b = st.columns([560, 954], gap="small")
        with a:
            with card("ct_bars", "Imports vs Exports by Country", "Top 8 partners by total trade"):
                p = v.pairs("partnerDesc", 8)
                if p.empty:
                    show(empty_figure(), "ct_bars")
                else:
                    fig = go.Figure()
                    names = list(p.index.astype(str))
                    fig.add_trace(go.Bar(x=[short(n, 12) for n in names], y=p["Import"], name="Imports", marker=dict(color=_c("import"), cornerradius=5), customdata=names,
                                         hovertemplate="<b>%{customdata}</b><br>Imports: " + VALUE_SYMBOL + "%{y:,.0f}<extra></extra>"))
                    fig.add_trace(go.Bar(x=[short(n, 12) for n in names], y=p["Export"], name="Exports", marker=dict(color=_c("export"), cornerradius=5), customdata=names,
                                         hovertemplate="<b>%{customdata}</b><br>Exports: " + VALUE_SYMBOL + "%{y:,.0f}<extra></extra>"))
                    fig.update_layout(barmode="group", bargap=0.2, bargroupgap=0.05)
                    fig.update_xaxes(tickangle=-30)
                    show(style_figure(fig), "ct_bars")
        with b:
            with card("ct_map", "Trade Value by Country", "Geographic distribution · color = trade value · Egypt in navy"):
                metric = st.segmented_control("Map metric", ["Total", "Imports", "Exports"], default="Total", key="ct_map_metric", label_visibility="collapsed") or "Total"
                col = {"Total": "Total", "Imports": "Import", "Exports": "Export"}[metric]
                show(fig_map(ct, col), "ct_map")
        c1, c2, c3, c4 = st.columns([420, 360, 350, 348], gap="small")
        with c1:
            with card("ct_annual", "Annual Imports vs Exports", "Selected countries / all partners"):
                an = v.annual
                show(fig_lines_years(an.index, {"Imports": (an["Import"].values, _c("import")), "Exports": (an["Export"].values, _c("export_line"))}) if not an.empty
                     else empty_figure(), "ct_annual")
        with c2:
            with card("ct_ins", "Country Insights", "Computed from the current selection"):
                bullets(country_insights(v))
        with c3:
            with card("ct_bal", "Trade Balance by Country", "Blue = surplus · orange = deficit"):
                show(fig_balance(ct), "ct_bal")
        with c4:
            with card("ct_mov", "Fastest-Growing Partners", "Latest year vs previous, same months"):
                show(fig_movers(v.growth["Import"], v.growth["Export"]), "ct_mov")


# =============================================================================
# 12. PAGE 6 — PRODUCTS | المنتجات
# =============================================================================
def _yearly_flow(df: pd.DataFrame, how: str):
    """Yearly series per flow for the product trend charts | سلاسل سنوية لكل حركة."""
    if df.empty or not {"Trade_Year", "flowDesc"}.issubset(df.columns):
        return None
    if how == "products":
        if "cmdCode" not in df:
            return None
        s = df.groupby(["Trade_Year", "flowDesc"])["cmdCode"].nunique().unstack("flowDesc")
    else:  # value per kg
        if "netWgt" not in df:
            return None
        d = df[df["netWgt"] > 0]
        g = d.groupby(["Trade_Year", "flowDesc"]).agg(v=("primaryValue", "sum"), w=("netWgt", "sum"))
        s = (g["v"] / g["w"]).unstack("flowDesc")
    for f in ("Import", "Export"):
        if f not in s.columns:
            s[f] = np.nan
    return s.sort_index()


def opportunity_items(v: View) -> list[str]:
    pm = v.pm
    if pm.empty:
        return []
    mk = opportunity_masks(pm)
    dep = pm[mk["High Import Dependency"] | mk["High Import / Low Export"]]
    pot = pm[mk["High Export / Growing Export"] | mk["Growing Export / Diversified Markets"]]
    dec = pm[mk["Export Decline"]]

    def names(frame, col, n=2):
        return ", ".join(short(x, 16) for x in frame.nlargest(n, col)["Description"]) or "—"

    return [f"{len(dep)} high-import, concentrated or low-export products → substitution review. Top: {names(dep, 'Import')}.",
            f"{len(pot)} growing-export products → scale-up. Top: {names(pot, 'Export')}.",
            f"{len(dec)} large declining exports → investigate. Top: {names(dec, 'Export')}."]


def render_products(v: View):
    df, pm = v.df, v.pm
    imp_p, exp_p = nunique(v.imp_df, "cmdCode", "Item_ID"), nunique(v.exp_df, "cmdCode", "Item_ID")
    top_row = top_table(df, "cmdCode", 1)
    top_name = short(product_names(df, top_row["cmdCode"])[0], 40) if len(top_row) else "—"
    tot_val = float(df["primaryValue"].sum()) if "primaryValue" in df else 0.0
    h = hhi(pm["Total"][pm["Total"] > 0]) if not pm.empty and (pm["Total"] > 0).any() else np.nan
    top10 = pm["Total"].nlargest(10).sum() / pm["Total"].sum() * 100 if not pm.empty and pm["Total"].sum() > 0 else np.nan
    kpi_cards([
        ("▦", "Total Products", f"{nunique(df, 'cmdCode', 'Item_ID'):,}", "Distinct HS products", None),
        ("↓", "Imported Products", f"{imp_p:,}", "With import records", None),
        ("↑", "Exported Products", f"{exp_p:,}", "With export records", None),
        ("★", "Top Product by Trade", top_name, f"{money(top_row['Value'].iloc[0])} · {top_row['Value'].iloc[0] / tot_val * 100:.1f}%" if len(top_row) and tot_val else "no data", None),
        ("◎", "Concentration (HHI)", f"{h:,.0f}" if np.isfinite(h) else "—", f"Top 10 = {top10:.1f}% of trade" if np.isfinite(top10) else "needs data", None),
    ])
    with st.container(key="body"):
        left, right = st.columns([1030, 484], gap="small")
        with left:
            with card("pr_map", "Trade Value by Partner Country", "Where the selected products are traded · color = trade value"):
                metric = st.segmented_control("Map metric", ["Total", "Imports", "Exports"], default="Total", key="pr_map_metric", label_visibility="collapsed") or "Total"
                col = {"Total": "Total", "Imports": "Import", "Exports": "Export"}[metric]
                show(fig_map(v.ctable, col), "pr_map")
            a, b, c = st.columns(3, gap="small")
            with a:
                t = top_table(v.imp_df, "cmdCode", 6)
                with card("pr_imp", "Top Imported Products", "Highest import cost"):
                    show(fig_hbar(product_names(df, t["cmdCode"]), t["Value"], _c("import"), [weight_hint(w) for w in t["Weight"]]) if len(t) else empty_figure(), "pr_imp")
            with b:
                t = top_table(v.exp_df, "cmdCode", 6)
                with card("pr_exp", "Top Exported Products", "Highest export revenue"):
                    show(fig_hbar(product_names(df, t["cmdCode"]), t["Value"], _c("export"), [weight_hint(w) for w in t["Weight"]]) if len(t) else empty_figure(), "pr_exp")
            with c:
                with card("pr_opp", "Opportunities", "Growth & investment screening"):
                    bullets(opportunity_items(v))
                    st.html('<div class="card-note">Screening aids, not forecasts.</div>')
        with right:
            an = v.annual
            with card("pr_t1", "Annual Trade Value", "Imports vs Exports per year"):
                show(fig_lines_years(an.index, {"Imports": (an["Import"].values, _c("import")), "Exports": (an["Export"].values, _c("export_line"))}) if not an.empty
                     else empty_figure(), "pr_t1")
            act = _yearly_flow(df, "products")
            with card("pr_t2", "Active Products by Year", "Distinct HS products traded"):
                show(fig_lines_years(act.index, {"Imports": (act["Import"].values, _c("import")), "Exports": (act["Export"].values, _c("export_line"))}, unit="", yfmt=None)
                     if act is not None and len(act) else empty_figure(), "pr_t2")
            kg = _yearly_flow(df, "kg")
            with card("pr_t3", "Value per Kg", "US$ per kg of net weight, by year"):
                show(fig_lines_years(kg.index, {"Imports": (kg["Import"].values, _c("import")), "Exports": (kg["Export"].values, _c("export_line"))}, yfmt="2f")
                     if kg is not None and len(kg) else empty_figure("Net weight is not available."), "pr_t3")


# =============================================================================
# 13. PAGE 7 — EXCHANGE RATE | سعر الصرف
# =============================================================================
def fx_text(v: View, m: pd.DataFrame, fx_y: pd.Series, infl_m: pd.Series | None) -> tuple[list[str], list[str]]:
    """(observed insights, recommended actions) — every statement is computed from the filtered data."""
    year_of = m.index.str.slice(0, 4)
    ins, rec = [], []
    chg = m[["Import", "Export", "FX"]].pct_change().replace([np.inf, -np.inf], np.nan) * 100
    imp_y, exp_y = m["Import"].groupby(year_of).mean(), m["Export"].groupby(year_of).mean()
    egp_y = (m["Import"] * m["FX"]).groupby(year_of).mean()
    fx_tot = (fx_y.iloc[-1] / fx_y.iloc[0] - 1) * 100 if len(fx_y) > 1 else np.nan
    y0, y1 = (fx_y.index[0], fx_y.index[-1]) if len(fx_y) > 1 else (None, None)
    if len(fx_y) > 1:
        ins.append(f"EGP moved from {fx_y.iloc[0]:,.1f} ({y0}) to {fx_y.iloc[-1]:,.1f} ({y1}) per USD ({pct_text(fx_tot)}, annual averages).")
        g_imp, g_egp, g_exp = pct_change(imp_y.iloc[-1], imp_y.iloc[0]), pct_change(egp_y.iloc[-1], egp_y.iloc[0]), pct_change(exp_y.iloc[-1], exp_y.iloc[0])
        ins.append(f"Average monthly imports {y0}→{y1}: {pct_text(g_imp)} in USD but {pct_text(g_egp)} in EGP terms; exports {pct_text(g_exp)} in USD.")
        bal = (exp_y - imp_y)
        ins.append(f"Average monthly trade balance moved from {money(bal.iloc[0])} to {money(bal.iloc[-1])}.")
    if infl_m is not None and infl_m.notna().sum() > 1:
        iy = infl_m.reindex(m.index).groupby(year_of).mean().dropna()
        if len(iy) > 1:
            ins.append(f"Inflation (as reported) averaged {iy.iloc[0]:,.2f} in {iy.index[0]} and {iy.iloc[-1]:,.2f} in {iy.index[-1]}.")
    valid = chg.dropna()
    if len(valid) >= 8:
        thr = valid["FX"].quantile(.9)
        hi_m = valid[valid["FX"] >= max(thr, 0)]
        lo_m = valid.drop(hi_m.index)
        if len(hi_m):
            ins.append(f"In the {len(hi_m)} months of sharpest depreciation (≥ {thr:.1f}%/month) imports changed {pct_text(hi_m['Import'].mean())} on average vs "
                       f"{pct_text(lo_m['Import'].mean())} otherwise; exports {pct_text(hi_m['Export'].mean())} vs {pct_text(lo_m['Export'].mean())}.")
    # ----- recommendations (rule-based on the numbers above) -----
    pm = v.pm
    dep_names = ""
    if not pm.empty:
        mk = opportunity_masks(pm)
        dep = pm[mk["High Import Dependency"] | mk["High Import / Low Export"]]
        dep_names = ", ".join(short(x, 30) for x in dep.nlargest(3, "Import")["Description"])
    top_exp = v.growth["Export"]
    top_exp_names = ", ".join(top_exp[top_exp["Growth"] > 0].nlargest(3, "Growth")["Country"]) if len(top_exp) else ""
    if np.isfinite(fx_tot):
        if fx_tot >= 10:
            rec.append(f"EGP weakened {fx_tot:.0f}% over the period: plan import budgets in EGP terms (the average monthly import bill rose {pct_text(g_egp)} in EGP vs {pct_text(g_imp)} in USD)"
                       + (f" and review import-substitution candidates: {dep_names}." if dep_names else "."))
            if g_exp > 0:
                rec.append(f"Exports grew {pct_text(g_exp)} in USD while the EGP weakened — consistent with, but not proof of, a competitiveness gain; "
                           + (f"prioritise destinations with rising exports: {top_exp_names}." if top_exp_names else "monitor destination-level growth."))
            else:
                rec.append(f"Exports did not grow ({pct_text(g_exp)} in USD) despite a weaker EGP — look at non-price factors (supply, foreign demand); this dataset cannot identify them.")
        elif fx_tot <= -10:
            rec.append(f"EGP strengthened {abs(fx_tot):.0f}%: review exporter margins and price competitiveness in the main markets"
                       + (f" ({top_exp_names})." if top_exp_names else "."))
        else:
            rec.append(f"The exchange rate was broadly stable ({pct_text(fx_tot)}): FX is unlikely to explain most of the change in trade over this selection.")
    rp = chg[["FX", "Import"]].dropna()
    re_ = chg[["FX", "Export"]].dropna()
    if len(rp) >= 8 and len(re_) >= 8:
        r_i, r_e = rp["FX"].corr(rp["Import"]), re_["FX"].corr(re_["Export"])
        strong = max(abs(r_i), abs(r_e)) >= .3
        rec.append((f"Month-to-month FX changes show a moderate association with trade (imports r = {r_i:+.2f}, exports r = {r_e:+.2f}): treat as a signal to monitor, not a cause."
                    if strong else
                    f"Month-to-month FX changes show only a weak association with trade (imports r = {r_i:+.2f}, exports r = {r_e:+.2f}): avoid FX-timing decisions based on this evidence alone."))
    prof = fx_profile(TABLES)
    rec.append(f"Data coverage: {prof['frequency'].lower()} rates, {prof['range']}, {prof['missing']}. Correlation here is observational — it does not establish causation.")
    return ins[:5], rec[:5]


def render_exchange(v: View):
    df = v.df
    imp, exp = v.totals
    m = v.fx
    if m is None:
        kpi_cards([("⇄", "Avg Exchange Rate", "—", "unavailable", None), ("◷", "Latest Exchange Rate", "—", "unavailable", None), ("Δ", "FX Rate Change", "—", "unavailable", None),
                   ("%", "Average Inflation Rate", "—", "unavailable", None), ("EGP", "Import Bill (EGP)", "—", "unavailable", None)])
        with st.container(key="body"):
            st.warning("Exchange-rate data is missing for this selection. Required: the rates table (Dim_rate.csv) with a monthly date and Exchange_Rate (EGP per USD), "
                       "linked to the Fact table through Rate_ID. No exchange rates were invented.")
        return
    year_of = m.index.str.slice(0, 4)
    fx_y = m["FX"].groupby(year_of).mean()
    if len(fx_y) > 1:
        fx_chg, fx_note = (fx_y.iloc[-1] / fx_y.iloc[-2] - 1) * 100, f"{fx_y.index[-1]} vs {fx_y.index[-2]}"
    else:
        fx_chg, fx_note = (m["FX"].iloc[-1] / m["FX"].iloc[0] - 1) * 100, f"{month_label(m.index[0])} → {month_label(m.index[-1])}"
    infl_m = df.groupby("Year_Month")["Inflation_Rate"].mean() if "Inflation_Rate" in df.columns and df["Inflation_Rate"].notna().any() else None
    infl_y = infl_m.reindex(m.index).groupby(year_of).mean() if infl_m is not None else None
    if infl_m is not None and infl_m.dropna().size:
        raw = float(infl_m.reindex(m.index).mean())
        ratio = bool(infl_m.abs().max() <= 1)
        infl_txt, infl_note = (f"{raw * 100:,.2f}%", "Values ×100") if ratio else (f"{raw:,.2f}%", "Monthly mean")
    else:
        infl_txt, infl_note = "—", "Inflation_Rate not in the data"
    bill = float((m["Import"] * m["FX"]).sum())
    kpi_cards([
        ("⇄", "Avg Exchange Rate", f"{m['FX'].mean():,.2f}", "EGP per USD", None),
        ("◷", "Latest Exchange Rate", f"{m['FX'].iloc[-1]:,.2f}", month_label(m.index[-1]), None),
        ("Δ", "FX Rate Change", pct_text(fx_chg), fx_note, tone_of(-fx_chg) if np.isfinite(fx_chg) else None),
        ("%", "Average Inflation Rate", infl_txt, infl_note, None),
        ("EGP", "Import Bill (EGP)", egp(bill), "Imports × monthly rate", None),
    ])
    chg = m[["Import", "Export", "FX"]].pct_change().replace([np.inf, -np.inf], np.nan) * 100
    ins, rec = fx_text(v, m, fx_y, infl_m)
    with st.container(key="body"):
        a, b, c, d = st.columns([500, 420, 290, 288], gap="small")
        with a:
            with card("fx_main", "Exchange Rate Trend (EGP / USD)", "Monthly average · markers = months"):
                show(fig_fx_main(m, infl_m), "fx_main")
        with b:
            with card("fx_trade", "Imports & Exports vs Exchange Rate", "Monthly trade value (left) · USD/EGP (right)"):
                show(fig_fx_trade(m), "fx_trade")
        with c:
            with card("fx_annual", "Annual Exchange Rate", "Average per year · % change · inflation"):
                show(fig_fx_annual(fx_y, infl_y), "fx_annual")
        with d:
            fig, sub = fig_fx_scatter(chg)
            with card("fx_scatter", "Monthly FX Impact", sub or "Monthly % changes · association, not causation"):
                show(fig, "fx_scatter")
        with st.container(key="c_fx_rec"):
            st.html('<div class="rec-t">Recommendations</div><div class="rec-grid"><div><div class="rec-h">Key insights (observed)</div>'
                    f'<ul class="rec-list">{"".join(f"<li>{esc(i)}</li>" for i in ins) or "<li>Not enough data in the current selection.</li>"}</ul></div>'
                    f'<div><div class="rec-h">Recommended actions (rule-based)</div><ul class="rec-list act">{"".join(f"<li>{esc(i)}</li>" for i in rec)}</ul></div></div>')


# =============================================================================
# 14. PAGE 1 — INTRODUCTION | المقدمة
# =============================================================================
AVATAR_SVG = ""  # the avatar silhouette is drawn with CSS (the HTML sanitizer strips inline SVG)


def render_intro():
    hero = asset_uri("hero.jpg")
    bg = f'<img class="bg" src="{hero}" alt="">' if hero else ""
    logos = ""
    for name, cls in (("logo_egytrade.png", "lg full"), ("logo_digital_pioneers.png", "lg"), ("logo_ministry.png", "lg")):
        uri = asset_uri(name)
        if uri:
            logos += f'<div class="{cls}"><img src="{uri}" alt=""></div>'
    team = "".join(f'<div class="mem"><div class="av">{AVATAR_SVG}</div><div><div class="nm">{esc(n)}</div><div class="rl">{esc(r)}</div></div></div>' for n, r in TEAM)
    with st.container(key="intro"):
        st.html(
            f'<div class="intro"><div class="hero">{bg}<div class="shade"></div><div class="hero-txt"><div class="h1">{PROJECT_SHORT}</div>'
            f'<div class="h2">{esc(PROJECT_NAME)}</div><div class="h3">{esc(STUDY_PERIOD)}</div></div><div class="logos">{logos}</div></div>'
            f'<div class="inst"><div class="av">{AVATAR_SVG}</div><div><div class="nm">{esc(INSTRUCTOR[0])}</div><div class="rl">{esc(INSTRUCTOR[1])}</div></div></div>'
            f'<div class="team">{team}</div></div>')
        st.button("Explore the Dashboard  →", key="start", on_click=go_to, args=("Overview",), width="stretch")


# =============================================================================
# 15. ROUTER | التوجيه
# =============================================================================
_qp = st.query_params.get("page")
st.session_state.setdefault("page", _qp if _qp in ALL_PAGES else "Introduction")
ACTIVE_PAGE = st.session_state["page"] if st.session_state["page"] in ALL_PAGES else "Introduction"

try:
    TABLES, MODEL = prepare_data(str(DATA_DIR))
    DATA_READY, LOAD_ERROR = True, None
except Exception as error:  # noqa: BLE001 — shown to the user instead of a traceback
    TABLES, MODEL = None, None
    DATA_READY, LOAD_ERROR = False, str(error)

st.html(build_css(GEOMETRY.get(ACTIVE_PAGE)))

if ACTIVE_PAGE == "Introduction":
    render_intro()
else:
    render_nav(ACTIVE_PAGE, DATA_READY)
    with st.container(key="content"):
        if not DATA_READY:
            st.error(f"{LOAD_ERROR or 'Unknown loading error'}\n\nExpected folder: {DATA_DIR}")
        elif "primaryValue" not in MODEL.columns or "flowDesc" not in MODEL.columns:
            st.error("The Fact table must contain primaryValue and a flow description (flowDesc). Check the CSV files and the Dim_Flow join.")
        else:
            FLT = render_header(ACTIVE_PAGE, MODEL)
            VIEW = get_view(str(DATA_DIR), (FLT.years, FLT.lo, FLT.hi, FLT.countries, FLT.products))
            if ACTIVE_PAGE == "Overview":
                render_overview(VIEW)
            elif ACTIVE_PAGE == "Import":
                render_flow(VIEW, "Import")
            elif ACTIVE_PAGE == "Export":
                render_flow(VIEW, "Export")
            elif ACTIVE_PAGE == "Countries":
                render_countries(VIEW)
            elif ACTIVE_PAGE == "Products":
                render_products(VIEW)
            elif ACTIVE_PAGE == "Exchange Rate":
                render_exchange(VIEW)

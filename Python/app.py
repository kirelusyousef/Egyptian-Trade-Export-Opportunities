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
# 02. DESIGN SYSTEM | نظام التصميم — light PDF palette (default) or Dark Luxury via EGY_TRADE_THEME=dark
# =============================================================================
_LIGHT = {  # PDF template palette (sampled from the PDF render)
    "bg": "#FCFDFA", "panel": "#DDE2E7", "tile": "#C8D1D9", "tile_icon": "#FFFFFF", "card": "#FFFFFF", "card_line": "#E1E6EA", "line": "#E1E6EA", "grid": "#E5E6E4",
    "shadow": "rgba(0,28,48,.14)", "shadow_soft": "rgba(0,28,48,.045)",
    "ink": "#001C30", "ink_soft": "#3B5368", "muted": "#6B7F90",
    "btn": "#C8D1D9", "btn_hover": "#B9C5CF", "btn_ink": "#001C30", "btn_active": "#001C30", "btn_active_ink": "#FFFFFF",
    "filter": "#447BA3", "filter_hover": "#3A6C91", "filter_ink": "#FFFFFF", "tip_bg": "#FFFFFF", "ring": "#FFFFFF",
    "import": "#FF9200", "import_map": "#DA8C3E", "export": "#447BA3", "export_line": "#4A7FF7", "export_map": "#1D90CF",
    "fx": "#7B5BD9", "pos": "#2E9E6B", "neg": "#D64545",
    "land": "#E7ECF0", "map_line": "#FFFFFF", "home": "#001C30",
    "intro_a": "#116D6E", "intro_b": "#103A57", "cta": "#FF9A2E", "cta_hover": "#FFAE57", "cta_ink": "#001C30", "title_orange": "#FF9A2E",
    "avatar_bg": "#ECF8FF", "avatar_ink": "#001C30", "icon_ink": "#001C30",
}
_DARK = {  # Black & Gold Dark Luxury: Black #000000 · Deep Navy #14213D · Gold #FCA311 · White #FFFFFF · Light Gray #E5E5E5
    "bg": "#000000", "panel": "#14213D", "tile": "#14213D", "tile_icon": "#FCA311", "card": "#000000", "card_line": "#3A3220", "line": "#2A3658", "grid": "#1B2745",
    "shadow": "rgba(252,163,17,.22)", "shadow_soft": "rgba(0,0,0,.5)",
    "ink": "#FFFFFF", "ink_soft": "#E5E5E5", "muted": "#A9AFBD",
    "btn": "#000000", "btn_hover": "#0B1328", "btn_ink": "#FFFFFF", "btn_active": "#FCA311", "btn_active_ink": "#000000",
    "filter": "#FCA311", "filter_hover": "#E08E08", "filter_ink": "#000000", "tip_bg": "#14213D", "ring": "#000000",
    "import": "#FCA311", "import_map": "#FCA311", "export": "#FFFFFF", "export_line": "#FFFFFF", "export_map": "#E5E5E5",
    "fx": "#FFFFFF", "pos": "#5FD38D", "neg": "#FF6B6B",
    "land": "#14213D", "map_line": "#000000", "home": "#000000",
    "intro_a": "#14213D", "intro_b": "#000000", "cta": "#FCA311", "cta_hover": "#FFB844", "cta_ink": "#000000", "title_orange": "#FCA311",
    "avatar_bg": "#E5E5E5", "avatar_ink": "#14213D", "icon_ink": "#000000",
}
THEME = os.environ.get("EGY_TRADE_THEME", "light").strip().lower()      # default: light (PDF template palette)
THEME = THEME if THEME in ("dark", "light") else "light"
COLORS = _DARK if THEME == "dark" else _LIGHT          # <- edit _LIGHT above to apply your own palette
# Donut slices, 6 line series and map scales per theme | ألوان الدونات والسلاسل
DONUT_COLORS = (["#FCA311", "#FFFFFF", "#FFD27A", "#C98410", "#9FB0D0", "#4D628F"] if THEME == "dark"
                else ["#4A7FF7", "#AE8DF5", "#F3B86B", "#FFDE59", "#9FB3C8", "#C8D1D9"])
SERIES_COLORS = (["#FCA311", "#FFFFFF", "#FFD27A", "#9FB0D0", "#C98410", "#6F86B8"] if THEME == "dark"
                 else ["#FF9200", "#447BA3", "#4A7FF7", "#AE8DF5", "#F3B86B", "#7B5BD9"])
SERIES_DASH = ["solid", "solid", "dash", "dash", "dot", "dot"]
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
.st-key-nav button{width:100%;height:54u;min-height:54u;padding:0 10u;border-radius:999px;border:1px solid var(--line)!important;background:var(--btn);color:var(--btn_ink);
  box-shadow:none;transition:background .18s ease,color .18s ease,transform .18s ease;}
.st-key-nav button *:not([data-testid="stIconMaterial"]){font-size:23u!important;font-weight:700!important;color:var(--btn_ink)!important;line-height:1.2!important;}
.st-key-nav button:hover{background:var(--btn_hover);border-color:var(--filter)!important;transform:translateX(3u);}
.st-key-nav button[data-testid="stBaseButton-primary"]{background:var(--btn_active);border-color:var(--btn_active)!important;}
.st-key-nav button[data-testid="stBaseButton-primary"] *{color:var(--btn_active_ink)!important;}
.st-key-nav button:focus{box-shadow:none!important;outline:none;}
[data-testid="stLayoutWrapper"]:has(>.st-key-nav_bottom){margin-top:auto;}
.st-key-nav_bottom{gap:12u!important;display:flex;flex-direction:column;}
.st-key-nav_bottom button,.st-key-nav_bottom [data-testid="stPopoverButton"]{height:44u!important;min-height:44u!important;width:100%;background:transparent!important;
  border:2u solid var(--line)!important;border-radius:999px;}
.st-key-nav_bottom button *:not([data-testid="stIconMaterial"]){font-size:17u!important;font-weight:600!important;color:var(--ink_soft)!important;}
.st-key-nav_bottom button:hover{background:var(--btn_hover)!important;}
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
.st-key-hdr [data-testid="stPopoverButton"]{width:100%;height:54u;min-height:54u;border-radius:20u;border:0!important;background:var(--filter);color:var(--filter_ink);padding:0 16u;
  transition:background .18s ease,transform .18s ease;box-shadow:none;justify-content:space-between;}
.st-key-hdr [data-testid="stPopoverButton"]:hover{background:var(--filter_hover);transform:translateY(-1u);}
.st-key-hdr [data-testid="stPopoverButton"] *{color:var(--filter_ink)!important;}
.st-key-hdr [data-testid="stPopoverButton"] *:not([data-testid="stIconMaterial"]){font-size:18u!important;font-weight:600!important;}
.st-key-hdr [data-testid="stPopoverButton"] p{white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.st-key-hdr .stButton button{width:100%;height:54u;min-height:54u;border-radius:20u;background:transparent;border:2u solid var(--filter)!important;color:var(--ink);
  transition:background .18s ease,color .18s ease;}
.st-key-hdr .stButton button *{font-size:17u!important;font-weight:700!important;color:var(--filter)!important;}
.st-key-hdr .stButton button:hover{background:var(--filter);}
.st-key-hdr .stButton button:hover *{color:var(--filter_ink)!important;}
/* Clicking the chevron would swap the icon node mid-click and Streamlit would read it as an outside click: let the click hit the button itself. */
[data-testid="stPopoverButton"] [data-testid="stIconMaterial"]{pointer-events:none!important;}
[data-testid="stPopoverButton"]>div{width:100%;justify-content:space-between;}
[data-testid="stPopoverBody"]{min-width:520u;border-radius:18u!important;}

/* ---------- KPI row ---------- */
.st-key-kpis{height:105u;}
.st-key-kpis [data-testid="stHorizontalBlock"]{gap:64u!important;height:105u;}
.st-key-kpis [data-testid="stColumn"],.st-key-kpis [data-testid="stElementContainer"],.st-key-kpis [data-testid="stHtml"]{height:105u;}
.kpi{display:flex;align-items:center;gap:12u;height:105u;box-sizing:border-box;background:var(--tile);border:1px solid var(--line);border-radius:26u;padding:0 20u 0 16u;
  transition:transform .18s ease,box-shadow .18s ease;}
.kpi:hover{transform:translateY(-3u);box-shadow:0 8u 18u var(--shadow);border-color:var(--filter);}
.kpi .ki{flex:none;width:46u;height:46u;border-radius:50%;background:var(--tile_icon);display:flex;align-items:center;justify-content:center;font-size:22u;color:var(--icon_ink);}
.kpi .kt{flex:1;min-width:0;text-align:right;}
.kpi .kl{font-size:12.5u;font-weight:600;color:var(--ink_soft);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:1.3;}
.kpi .kv{font-size:34u;font-weight:800;color:var(--ink);line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.kpi .kv.lg{font-size:30u;} .kpi .kv.md{font-size:25u;} .kpi .kv.ms{font-size:21u;} .kpi .kv.sm{font-size:18u;} .kpi .kv.xs{font-size:15u;line-height:1.15;white-space:normal;display:-webkit-box;-webkit-line-clamp:2;-webkit-box-orient:vertical;}
.kpi .kd{font-size:12u;font-weight:600;color:var(--ink_soft);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:1.3;}
.kpi .kd.up{color:var(--pos);} .kpi .kd.down{color:var(--neg);}

/* ---------- Body & chart cards ---------- */
.st-key-body{height:100%;display:flex;flex-direction:column;gap:24u!important;}
.st-key-body [data-testid="stHorizontalBlock"]{gap:24u!important;}
[class*="st-key-c_"]{position:relative;box-sizing:border-box;background:var(--card);border:1px solid var(--card_line);border-radius:24u;padding:15u 18u 10u 18u!important;
  gap:0!important;display:flex;flex-direction:column;overflow:hidden;box-shadow:0 2u 10u var(--shadow_soft);}
[class*="st-key-c_"] .ct{font-size:18u;font-weight:700;color:var(--ink);line-height:1.25;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
[class*="st-key-c_"] .cs{font-size:12u;font-weight:500;color:var(--muted);line-height:1.3;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
[class*="st-key-c_"]>[data-testid="stElementContainer"]:has([data-testid="stPlotlyChart"]){flex:1 1 0;min-height:0;}
[class*="st-key-c_"] [data-testid="stFullScreenFrame"],[class*="st-key-c_"] [data-testid="stPlotlyChart"]{height:100%!important;}
[class*="st-key-c_"] [data-testid="stHtml"]{width:100%;}
/* donut cards: the ring column stretches to the card height, legend column is vertically centred */
.st-key-body [class*="st-key-c_"] [data-testid="stLayoutWrapper"]:has(>[data-testid="stHorizontalBlock"]){flex:1 1 0;min-height:0;}
.st-key-body [class*="st-key-c_"] [data-testid="stHorizontalBlock"]{height:100%;gap:6u!important;align-items:stretch;}
.st-key-body [class*="st-key-c_"] [data-testid="stColumn"]{height:100%;}
.st-key-body [class*="st-key-c_"] [data-testid="stColumn"]>[data-testid="stVerticalBlock"]{height:100%;}
.st-key-body [class*="st-key-c_"] [data-testid="stColumn"] [data-testid="stElementContainer"]:has([data-testid="stPlotlyChart"]){flex:1 1 0;min-height:0;height:100%;}
.dl{display:flex;flex-direction:column;justify-content:center;gap:6u;width:100%;}
.dl.grid{display:grid;grid-template-columns:1fr 1fr;column-gap:16u;row-gap:4u;padding-top:4u;}
.dl-row{display:flex;align-items:center;gap:8u;min-width:0;}
.dl-dot{flex:none;width:13u;height:13u;border-radius:4u;}
.dl-txt{flex:1;min-width:0;}
.dl-name{font-size:13u;font-weight:700;color:var(--ink);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;line-height:1.2;}
.dl-val{font-size:11.5u;font-weight:500;color:var(--muted);white-space:nowrap;line-height:1.2;}
.dl-pct{flex:none;font-size:14u;font-weight:800;color:var(--ink);}
.st-key-c_fx_rec{background:var(--tile)!important;border:0!important;border-radius:40u!important;padding:18u 22u 10u 22u!important;box-shadow:none!important;}
.st-key-c_fx_rec .rec-t{font-size:21u;font-weight:800;color:var(--ink);line-height:1.2;margin-bottom:10u;}
.st-key-c_fx_rec .rec-grid{display:block;}
.rec-h{font-size:12.5u;font-weight:800;letter-spacing:.6u;text-transform:uppercase;color:var(--filter);margin:6u 0 5u 0;}
.rec-list{list-style:none;margin:0;padding:0;}
.rec-list li{position:relative;padding-left:18u;margin-bottom:5u;font-size:12.5u;line-height:1.34;font-weight:500;color:var(--ink);}
.rec-list li::before{content:"";position:absolute;left:1u;top:6u;width:8u;height:8u;border-radius:50%;background:var(--filter);}
.rec-list.act li::before{background:var(--import);}
.ins-list{list-style:none;margin:6u 0 0 0;padding:0;}
.ins-list li{position:relative;padding-left:18u;margin-bottom:7u;font-size:13.5u;line-height:1.35;font-weight:500;color:var(--ink);}
.ins-list li::before{content:"";position:absolute;left:1u;top:6u;width:8u;height:8u;border-radius:50%;background:var(--filter);}
.card-note{font-size:12u;color:var(--muted);margin-top:4u;line-height:1.35;}
/* segmented control (map metric) pinned to the card's top-right corner */
.st-key-ct_map_metric,.st-key-pr_map_metric,.st-key-pr_trend_view{position:absolute!important;top:11u;right:16u;width:auto!important;z-index:5;}
.st-key-ct_map_metric button,.st-key-pr_map_metric button,.st-key-pr_trend_view button{min-height:30u!important;height:30u!important;padding:0 14u!important;}
.st-key-ct_map_metric button *,.st-key-pr_map_metric button *,.st-key-pr_trend_view button *{font-size:13u!important;font-weight:600!important;}

/* ---------- Introduction page ---------- */
.st-key-intro{position:relative;flex:none!important;width:1920u!important;min-width:1920u;height:1080u;padding:0!important;gap:0!important;}
.intro{box-sizing:border-box;width:1920u;height:1080u;padding:58u 62u 40u 62u;display:grid;grid-template-rows:481u 138u 1fr;row-gap:28u;}
.intro .hero{position:relative;border-radius:30u;overflow:hidden;background-size:cover;background-position:center 52%;background-color:#0B4A63;box-shadow:0 10u 30u rgba(0,28,48,.18);}
.intro .hero .clip{position:absolute;inset:0;overflow:hidden;}
.intro .hero .scene{position:absolute;left:0;top:-41u;width:100%;aspect-ratio:3000 / 1184;}
.intro .hero .scene .bg{display:block;width:100%;height:100%;}
.intro .hero .scene .ship{position:absolute;left:55%;top:41.39%;width:40.67%;will-change:transform;animation:sail 11s cubic-bezier(.06,.55,.2,1) .5s both;}
@keyframes sail{from{transform:translateX(-250%);}to{transform:translateX(0);}}
@media (prefers-reduced-motion:reduce){.intro .hero .scene .ship{animation:none;}}
.intro .hero .shade{position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,22,40,.55) 0%,rgba(0,22,40,.10) 62%,rgba(0,22,40,0) 100%);}
.intro .hero-txt{position:relative;padding:44u 0 0 44u;color:#fff;text-shadow:0 3u 12u rgba(0,0,0,.55);}
.intro .h1{font-size:84u;font-weight:800;line-height:1.05;letter-spacing:1u;}
.intro .h2{font-size:38u;font-weight:700;line-height:1.25;margin-top:6u;}
.intro .h3{font-size:36u;font-weight:700;color:var(--title_orange);margin-top:8u;}
.intro .logos{position:absolute;top:30u;right:36u;display:flex;gap:20u;}
.intro .logos .lg{width:140u;height:140u;border-radius:50%;background:#fff;display:flex;align-items:center;justify-content:center;box-shadow:0 4u 14u rgba(0,0,0,.25);overflow:hidden;}
.intro .logos .lg img{max-width:66%;max-height:66%;object-fit:contain;}
.intro .logos .lg.full img{max-width:100%;max-height:100%;width:100%;height:100%;object-fit:cover;}
.intro .inst,.intro .mem{display:flex;align-items:center;gap:22u;background:linear-gradient(90deg,var(--intro_a),var(--intro_b));color:#fff;border:1px solid var(--line);box-sizing:border-box;}
.intro .inst{border-radius:30u;padding:0 22u;}
.intro .team{display:grid;grid-template-columns:repeat(3,1fr);grid-auto-rows:1fr;column-gap:160u;row-gap:16u;padding:0 4u;}
.intro .mem{border-radius:26u;padding:0 18u;transition:transform .18s ease,box-shadow .18s ease;}
.intro .mem:hover,.intro .inst:hover{transform:translateY(-3u);box-shadow:0 10u 24u rgba(0,28,48,.25);}
.intro .av{flex:none;width:84u;height:84u;border-radius:50%;background:var(--avatar_bg);display:flex;align-items:center;justify-content:center;}
.intro .mem .av{width:72u;height:72u;}
.intro .av{position:relative;overflow:hidden;}
.intro .av::before{content:"";position:absolute;width:32%;height:32%;left:34%;top:20%;border-radius:50%;background:var(--avatar_ink);}
.intro .av::after{content:"";position:absolute;width:62%;height:36%;left:19%;bottom:-6%;border-radius:50% 50% 0 0;background:var(--avatar_ink);}
.intro .nm{font-size:34u;font-weight:700;line-height:1.15;}
.intro .mem .nm{font-size:29u;}
.intro .rl{font-family:Georgia,"Times New Roman",serif!important;font-style:italic;font-size:29u;line-height:1.2;opacity:.95;}
.intro .mem .rl{font-size:26u;}
.st-key-start{position:absolute!important;left:104u;top:426u;width:372u;z-index:6;}
.st-key-start button{height:62u;min-height:62u;border-radius:999px;border:0!important;background:var(--cta);transition:transform .18s ease,box-shadow .18s ease,background .18s ease;
  box-shadow:0 6u 18u rgba(0,0,0,.3);}
.st-key-start button:hover{background:var(--cta_hover);transform:translateY(-2u);}
.st-key-start button *{font-size:22u!important;font-weight:800!important;color:var(--cta_ink)!important;}

/* ---------- Native widgets inside popovers (filters) ---------- */
[data-testid="stPopoverBody"] label p{font-size:14px;font-weight:600;color:var(--ink);}
[data-baseweb="popover"] li{font-size:14px;}
[data-baseweb="tag"]{background:var(--filter)!important;}
[data-baseweb="tag"] *{color:var(--filter_ink)!important;}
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
        "Item_ID": ["item_id", "Items_Id", "ItemID", "Item_Key"], "Category_Id": ["category_id", "Category_ID"],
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
        "Item_ID": ["item_id", "Item_Id", "Items_Id", "ItemID", "Item_Key", "ItemKey"],
        "cmdCode": ["CmdCode", "Hs_Code", "HS_Code", "hs_code", "HS6", "HS_6", "HSCode", "Commodity_Code", "Item_Code", "cmd_code", "Product_Code", "Code"],
        "cmdDesc": ["CmdDesc", "Item", "Item_Desc", "Description", "item_desc", "Item_Name", "HS_Desc", "HS_Description", "Commodity", "Commodity_Desc", "cmd_desc", "Product", "Product_Name"],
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
    _k = lambda s: re.sub(r"[^a-z0-9]", "", str(s).lower())          # 'HS Code' == 'hs_code' == 'HSCODE'
    lookup = {_k(col): col for col in result.columns}
    rename = {}
    for canonical, alternatives in COLUMN_ALIASES.get(table_name, {}).items():
        if canonical in result.columns:
            continue
        for candidate in [canonical] + alternatives:
            original = lookup.get(_k(candidate))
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


def norm_hs(series: pd.Series) -> pd.Series:
    """HS codes as clean text: '10121.0' -> '010121' (spreadsheets drop leading zeros; HS codes have an even length 2/4/6)."""
    code = series.astype("string").str.strip().str.replace(r"\.0+$", "", regex=True)
    digits = code.str.fullmatch(r"\d+").fillna(False)
    code = code.mask(digits & (code.str.len() % 2 == 1), "0" + code)
    return code.astype(object).where(code.notna(), np.nan)


def detect_item_columns(items: pd.DataFrame):
    """When Dim_Items uses unexpected column names, find the HS-code column (digit strings, 2-10 long) and the
    name/description column (longest text) by looking at the DATA, never by guessing values | اكتشاف أعمدة الكود والاسم من البيانات."""
    notes, items = [], items.copy()
    others = [c for c in items.columns if c != "Item_ID"]
    if "cmdCode" not in items.columns:
        for c in others:
            s = items[c].dropna().astype(str).str.strip()
            if len(s) and s.str.fullmatch(r"\d{2,10}(\.0+)?").mean() > 0.8 and c != "cmdDesc":
                items = items.rename(columns={c: "cmdCode"})
                notes.append(f"Dim_Items: column '{c}' was used as the HS code (cmdCode).")
                break
    if "cmdDesc" not in items.columns:
        text = [c for c in items.columns if c not in ("Item_ID", "cmdCode") and not pd.api.types.is_numeric_dtype(items[c])]
        if text:
            best = max(text, key=lambda c: items[c].dropna().astype(str).str.len().mean())
            items = items.rename(columns={best: "cmdDesc"})
            notes.append(f"Dim_Items: column '{best}' was used as the product name (cmdDesc).")
    return items, notes


def items_preview(tables: dict, n: int = 3) -> pd.DataFrame:
    """First n rows of Dim_Items as they are read by the app: Item_ID · HS code · first 3 words of the name."""
    items = tables.get("items")
    if items is None or items.empty:
        return pd.DataFrame(columns=["Item_ID", "HS code", "Name (first 3 words)"])
    head = items.head(n)
    words = head["cmdDesc"].astype(str).str.split().str[:3].str.join(" ") if "cmdDesc" in head else pd.Series([""] * len(head), index=head.index)
    return pd.DataFrame({"Item_ID": head["Item_ID"].astype(str).values if "Item_ID" in head else [""] * len(head),
                         "HS code": head["cmdCode"].astype(str).values if "cmdCode" in head else ["—"] * len(head),
                         "Name (first 3 words)": words.values})


def align_keys(left: pd.Series, right: pd.Series):
    """If a foreign key and its dimension key have different types (int vs text), compare both as clean text."""
    if left.dtype == right.dtype:
        return left, right
    clean = lambda s: s.astype(str).str.strip().str.replace(r"\.0+$", "", regex=True)
    return clean(left), clean(right)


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
        if key == "items":
            tables[key], notes = detect_item_columns(tables[key])
            tables.setdefault("_notes", pd.DataFrame({"note": []}))
            tables["_notes"] = pd.concat([tables["_notes"], pd.DataFrame({"note": notes})], ignore_index=True)
            if "cmdCode" in tables[key].columns:
                tables[key]["cmdCode"] = norm_hs(tables[key]["cmdCode"])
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
        left, right = align_keys(fact[fact_key], dim_use[dim_key])
        if left is not fact[fact_key]:          # key types differ -> join on clean text keys (data itself is untouched)
            dim_use = dim_use.assign(_mk=right.values).drop_duplicates("_mk")[[c for c in keep if c != dim_key] + ["_mk"]]
            fact = fact.assign(_mk=left.values).merge(dim_use, how="left", on="_mk", suffixes=("", f"_{table_name}"), validate="many_to_one").drop(columns="_mk")
        else:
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

    if "cmdCode" in fact.columns:                # HS code as clean text (leading zeros restored)
        fact["cmdCode"] = norm_hs(fact["cmdCode"])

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
    if "cmdDesc" not in d:
        return [str(c) for c in codes]
    desc = d.drop_duplicates("cmdCode").set_index("cmdCode")["cmdDesc"]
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



def items_link_report(tables: dict, model: pd.DataFrame) -> pd.DataFrame:
    """Is Dim_Items present, keyed, and linked to the Fact table? One row per check | هل جدول الأصناف موجود ومربوط؟"""
    rows = []
    items, fact = tables.get("items"), tables.get("fact")
    rows.append(("Dim_Items file found", "yes" if items is not None else "NO — expected Dim_Items.csv in the data folder", items is not None))
    if items is not None:
        has_key, has_code, has_desc = "Item_ID" in items.columns, "cmdCode" in items.columns, "cmdDesc" in items.columns
        rows.append(("Dim_Items columns", ", ".join(map(str, items.columns[:8])), True))
        rows.append(("Item key (Item_ID) in Dim_Items", "yes" if has_key else "NO — add/rename the key column to Item_ID", has_key))
        rows.append(("HS code column (cmdCode) in Dim_Items", "yes" if has_code else "NO — expected HS_Code / cmdCode / HS6 …", has_code))
        rows.append(("Description column (cmdDesc) in Dim_Items", "yes" if has_desc else "missing — HS codes will show without names", has_desc))
        if has_key:
            dup = int(items["Item_ID"].duplicated().sum())
            rows.append(("Duplicate Item_ID in Dim_Items", f"{dup:,}" + (" (first kept)" if dup else ""), dup == 0))
        if has_key and fact is not None and "Item_ID" in fact.columns:
            missing = int((~fact["Item_ID"].dropna().drop_duplicates().astype(str).str.replace(r"\.0+$", "", regex=True).isin(
                items["Item_ID"].astype(str).str.replace(r"\.0+$", "", regex=True))).sum())
            rows.append(("Fact Item_IDs missing from Dim_Items", f"{missing:,}", missing == 0))
        elif fact is not None and "Item_ID" not in fact.columns:
            rows.append(("Item key (Item_ID) in the Fact table", "NO — Fact cannot be linked to Dim_Items", False))
    if "cmdCode" in model.columns:
        share = float(model["cmdCode"].notna().mean() * 100)
        rows.append(("Fact rows linked to an HS code", f"{share:.2f}%", share >= 99.5))
        rows.append(("Distinct HS codes in the model", f"{model['cmdCode'].nunique():,}", True))
    else:
        rows.append(("HS code available in the model", "NO — products cannot be listed or filtered", False))
    return pd.DataFrame(rows, columns=["check", "result", "ok"])


def hs_status(tables: dict, model: pd.DataFrame) -> str | None:
    """None when HS products are usable, else a short human explanation of what is missing."""
    if "cmdCode" in model.columns and model["cmdCode"].notna().any():
        return None
    rep = items_link_report(tables, model)
    bad = rep[~rep["ok"]]
    return "HS products unavailable: " + "; ".join(f"{r.check} → {r.result}" for r in bad.itertuples()) if len(bad) else "HS products unavailable."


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
    categories: tuple = ()  # Category_Name values from the Category dimension (Fact.Category_Id -> Dim_Category)

    @property
    def active(self) -> bool:
        return bool(self.years or self.lo or self.hi or self.countries or self.products or self.categories)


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
    if f.categories and "Category_Name" in model:
        mask = both(mask, model["Category_Name"].astype(str).isin(list(f.categories)))
    return model if mask is None else model[mask]


class View:
    """Filtered data + lazily computed, memoised aggregates (each is computed once per filter set).
    بيانات مفلترة مع تجميعات تُحسب مرة واحدة لكل اختيار فلاتر."""

    def __init__(self, df: pd.DataFrame):
        self.df = df

    @cached_property
    def has_hs(self) -> bool:
        """True when HS codes (Dim_Items.cmdCode) reached the model for this selection."""
        return "cmdCode" in self.df.columns and bool(self.df["cmdCode"].notna().any())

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


    # ---------------- Category dimension (Fact.Category_Id -> Dim_Category.Category_Name) ----------------
    @cached_property
    def has_cat(self) -> bool:
        return "Category_Name" in self.df.columns and bool(self.df["Category_Name"].notna().any())

    @cached_property
    def cat_table(self) -> pd.DataFrame:
        """Category × [Import, Export, Balance, Total] | جدول الفئات."""
        return pivot_flow(self.df, "Category_Name") if self.has_cat else pd.DataFrame(columns=["Import", "Export", "Balance", "Total"])

    @cached_property
    def uncategorized_share(self) -> float:
        """Share of trade value whose Category_Id has no match in the Category table (reported, never hidden)."""
        if "Category_Name" not in self.df.columns or "primaryValue" not in self.df.columns:
            return float("nan")
        tot = float(self.df["primaryValue"].sum())
        return float(self.df.loc[self.df["Category_Name"].isna(), "primaryValue"].sum()) / tot * 100 if tot else 0.0

    def cat_monthly(self, flow: str, n: int = 6) -> pd.DataFrame:
        """Continuous monthly value for the top-n categories of a flow (columns ordered by total, descending)."""
        d = flow_data(self.df, flow)
        if d.empty or not self.has_cat or "Year_Month" not in d.columns:
            return pd.DataFrame()
        top = d.groupby("Category_Name")["primaryValue"].sum().sort_values(ascending=False)
        top = top[top > 0].head(n).index
        g = d[d["Category_Name"].isin(top)].groupby(["Year_Month", "Category_Name"])["primaryValue"].sum().unstack("Category_Name").reindex(columns=list(top))
        ym = self.df["Year_Month"].dropna()
        if ym.empty:
            return pd.DataFrame()
        return g.reindex(pd.period_range(ym.min(), ym.max(), freq="M").astype(str)).fillna(0.0)

    def cat_growth(self, flow: str) -> pd.DataFrame:
        return dim_growth(self.df, flow, "Category_Name") if self.has_cat else empty_growth()

    def share(self, dim_table: pd.DataFrame, col: str, n: int = 5):
        """(labels, values) — top n of an Import/Export/Total column plus 'Others' | حصص أعلى n."""
        if dim_table.empty or col not in dim_table:
            return [], []
        s = dim_table[col][dim_table[col] > 0].sort_values(ascending=False)
        labels, values = [str(i) for i in s.head(n).index], s.head(n).tolist()
        rest = float(s.iloc[n:].sum())
        if rest > 0:
            labels.append("Others")
            values.append(rest)
        return labels, values

    def country_share(self, flow: str, n: int = 5):
        ct = self.ctable
        return self.share(ct.set_index("Country") if not ct.empty else ct, flow, n)


def dim_growth(df: pd.DataFrame, flow: str | None, dim: str, min_base_share: float = .001) -> pd.DataFrame:
    """Growth by any dimension (e.g. Category_Name): latest year vs previous year over the same months.
    Same rule as country_growth; returns columns Country(=name), Current, Previous, Growth."""
    ys = years_in(df)
    d = flow_data(df, flow) if flow else df
    if len(ys) < 2 or d.empty or dim not in d.columns:
        return empty_growth()
    cur_y = ys[-1]
    months = df.loc[df["Trade_Year"] == cur_y, "Trade_Month"].dropna().unique()
    d = d[d["Trade_Month"].isin(months)]
    p = d[d["Trade_Year"].isin([cur_y, cur_y - 1])].pivot_table(index=dim, columns="Trade_Year", values="primaryValue", aggfunc="sum", fill_value=0)
    if cur_y not in p.columns or (cur_y - 1) not in p.columns:
        return empty_growth()
    out = pd.DataFrame({"Country": p.index.astype(str), "Current": p[cur_y].values, "Previous": p[cur_y - 1].values})
    out = out[(out["Previous"] > 0) & (out["Previous"] >= min_base_share * out["Previous"].sum())]
    out["Growth"] = (out["Current"] / out["Previous"] - 1) * 100
    return out.reset_index(drop=True)


@st.cache_data(show_spinner=False)
def category_options(data_dir: str) -> list[str]:
    """Category names taken from the Category dimension table (no invented values), busiest first, then the rest A–Z."""
    tables, model = prepare_data(data_dir)
    cat = tables.get("category")
    if cat is None or "Category_Name" not in cat.columns:
        return []
    names = [str(x).strip() for x in cat["Category_Name"].dropna().unique() if str(x).strip()]
    if not names:
        return []
    tot = model.groupby("Category_Name")["primaryValue"].sum() if "Category_Name" in model else pd.Series(dtype=float)
    busy = [n for n in tot.sort_values(ascending=False).index.astype(str) if n in set(names)]
    return busy + sorted(set(names) - set(busy))


@st.cache_data(show_spinner=False)
def hs_options(data_dir: str, categories: tuple = ()) -> list[str]:
    """HS products ('code · description'), restricted to the selected categories when any | منتجات HS ضمن الفئات المختارة."""
    _, model = prepare_data(data_dir)
    d = model[model["Category_Name"].astype(str).isin(list(categories))] if categories and "Category_Name" in model else model
    if "cmdCode" not in d:
        return []
    totals_ = d.groupby("cmdCode")["primaryValue"].sum().sort_values(ascending=False)
    desc = d.drop_duplicates("cmdCode").set_index("cmdCode")["cmdDesc"] if "cmdDesc" in d else pd.Series(dtype=str)
    return [f"{c} · {str(desc.get(c, ''))[:60]}" for c in totals_.index]


@st.cache_resource(show_spinner=False, max_entries=32)
def get_view(data_dir: str, key: tuple) -> View:
    """One memoised View per filter combination (shared, read-only) | View واحد لكل اختيار فلاتر."""
    _, model = prepare_data(data_dir)
    years, lo, hi, countries, products, categories = key
    return View(apply_filters(model, Flt(years, lo, hi, countries, products, categories)))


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
                tip = f"{label}: {value}" + (f" — {note}" if note else "") + (" (US$: K = thousand, M = million, B = billion)" if any(str(value).rstrip().endswith(x) for x in "KMBT") and "$" in str(value) else "")
                st.html(f'<div class="kpi" title="{esc(tip, True)}"><div class="ki">{icon}</div><div class="kt"><div class="kl">{esc(label)}</div>'
                        f'<div class="kv {size}">{esc(str(value))}</div><div class="kd {cls}">{arrow}{esc(note or " ")}</div></div></div>')


def legend_html(labels, values, colors, grid: bool = False) -> str:
    """Donut legend: colour dot · name · US$ value · percent — always fully readable (no overlap, no clipping)."""
    total = sum(values) or 1
    n = 14 if grid else 20
    rows = "".join(
        f'<div class="dl-row"><span class="dl-dot" style="background:{col}"></span><div class="dl-txt"><div class="dl-name">{esc(short(l, n))}</div>'
        f'<div class="dl-val">{esc(usd(v))}</div></div><div class="dl-pct">{v / total * 100:.1f}%</div></div>' for l, v, col in zip(labels, values, colors))
    return f'<div class="dl{" grid" if grid else ""}">{rows}</div>'


def donut_card(key: str, title: str, sub: str, labels, values, center_value: str, center_caption: str, ring: int = 60, stack: bool = False, colors=None):
    """Card with a maximised ring (+ legend beside it, or under it when stack=True)."""
    with card(key, title, sub):
        values = [float(v) for v in values]
        if not len(labels) or sum(values) <= 0:
            show(empty_figure(), key)
            return
        cols = (colors or DONUT_COLORS)[:len(labels)]
        fig = fig_donut(labels, values, center_value, center_caption, cols)
        if stack:
            show(fig, key)
            st.html(legend_html(labels, values, cols, grid=len(labels) > 3))
        else:
            ca, cb = st.columns([ring, 100 - ring], gap="small", vertical_alignment="center")
            with ca:
                show(fig, key)
            with cb:
                st.html(legend_html(labels, values, cols))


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
# 07. FIGURES | الرسوم — one consistent Plotly style; every tooltip uses compact K / M / B
# =============================================================================
def _c(key: str) -> str:
    return COLORS[key]


def words3(text, n: int = 3) -> str:
    """First n words of a text (e.g. the item name column of Dim_Items) | أول 3 كلمات."""
    t = " ".join(str(text).split()[:n]) if pd.notna(text) else ""
    return t


def hs_labels(df: pd.DataFrame, codes) -> tuple[list[str], list[str]]:
    """(tick labels, full labels) for HS products: 'code · first 3 words' for the axis, 'code · full name' for the tooltip."""
    desc = df.drop_duplicates("cmdCode").set_index("cmdCode")["cmdDesc"] if {"cmdCode", "cmdDesc"}.issubset(df.columns) else pd.Series(dtype=object)
    ticks, full = [], []
    for c in codes:
        d = desc.get(c, None)
        ticks.append(f"{c} · {words3(d)}" if words3(d) else str(c))
        full.append(f"{c} · {str(d).strip()}" if d is not None and str(d).strip() not in ("", "nan") else str(c))
    return ticks, full


def usd(value) -> str:
    """Tooltip money: US$8.00B / US$12.50M / US$8.00K — display only, values are never changed."""
    text = compact(value)
    if text == "—":
        return text
    return f"-US${text[1:]}" if text.startswith("-") else f"US${text}"


def usd_list(values) -> list[str]:
    return [usd(v) for v in values]


def rgba(hex_color: str, alpha: float) -> str:
    h = hex_color.lstrip("#")
    return f"rgba({int(h[0:2], 16)},{int(h[2:4], 16)},{int(h[4:6], 16)},{alpha})"


def _luma(hex_color: str) -> float:
    h = hex_color.lstrip("#")
    return 0.299 * int(h[0:2], 16) + 0.587 * int(h[2:4], 16) + 0.114 * int(h[4:6], 16)


def style_figure(fig: go.Figure, legend: bool = True, value_axis: str = "y") -> go.Figure:
    fig.update_layout(
        template="plotly_dark" if THEME == "dark" else "plotly_white", autosize=True, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT, color=_c("ink"), size=12), margin=dict(l=4, r=8, t=30 if legend else 6, b=4),
        showlegend=legend, bargap=0.28,
        legend=dict(orientation="h", x=0, y=1.0, yanchor="bottom", xanchor="left", font=dict(size=11, color=_c("ink_soft")), bgcolor="rgba(0,0,0,0)", itemsizing="constant"),
        hoverlabel=dict(bgcolor=_c("tip_bg"), bordercolor=_c("filter"), font=dict(color=_c("ink"), size=12, family=FONT)),
    )
    ax = dict(automargin=True, tickfont=dict(size=11, color=_c("ink_soft")), linecolor=_c("line"))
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


def fig_clustered_months(by_month: pd.DataFrame) -> go.Figure:
    if by_month.empty or (by_month[["Import", "Export"]].to_numpy() == 0).all():
        return empty_figure()
    fig = go.Figure()
    for col, name, color in (("Import", "Imports", _c("import")), ("Export", "Exports", _c("export"))):
        fig.add_trace(go.Bar(x=MONTH_NAMES, y=by_month[col].values, name=name, marker=dict(color=color, cornerradius=6), customdata=usd_list(by_month[col].values),
                             hovertemplate="<b>%{x}</b><br>" + name + ": %{customdata}<extra></extra>"))
    fig.update_layout(barmode="group", bargap=0.22, bargroupgap=0.06)
    return style_figure(fig)


def fig_cat_lines(df: pd.DataFrame) -> go.Figure:
    """Monthly value of the top categories (up to 6 distinguishable series, continuous timeline)."""
    if df.empty or float(df.to_numpy().sum()) <= 0:
        return empty_figure("No category data for the selected filters.")
    x = pd.to_datetime(df.index.astype(str) + "-01")
    fig = go.Figure()
    for i, col in enumerate(df.columns):
        nm = short(col, 26)
        fig.add_trace(go.Scatter(x=x, y=df[col].values, name=nm, mode="lines", line=dict(color=SERIES_COLORS[i % 6], width=2.6, dash=SERIES_DASH[i % 6]),
                                 customdata=usd_list(df[col].values), hovertemplate="<b>" + nm + "</b>: %{customdata}<extra></extra>"))
    fig.update_xaxes(tickformat="%b %Y", nticks=8)
    fig.update_layout(hovermode="x unified", margin=dict(l=4, r=8, t=52, b=4),
                      legend=dict(orientation="h", x=0, y=1.0, yanchor="bottom", font=dict(size=11, color=_c("ink_soft")), tracegroupgap=2))
    return style_figure(fig).update_layout(margin=dict(l=4, r=8, t=52, b=4))


def fig_monthly_trend(s: pd.Series, flow: str) -> go.Figure:
    """Continuous monthly timeline across all available months | السلسلة الشهرية الكاملة."""
    if s.empty or float(s.sum()) <= 0:
        return empty_figure()
    color = _c("import") if flow == "Import" else _c("export_line")
    label = "Imports" if flow == "Import" else "Exports"
    x = pd.to_datetime(s.index.astype(str) + "-01")
    fig = go.Figure(go.Scatter(x=x, y=s.values, name=label, mode="lines+markers", fill="tozeroy", fillcolor=rgba(color, .13), line=dict(color=color, width=3),
                               marker=dict(size=5, color=color), customdata=usd_list(s.values),
                               hovertemplate="<b>%{x|%b %Y}</b><br>" + label + ": %{customdata}<extra></extra>"))
    k = int(np.argmax(s.values))
    fig.add_annotation(x=x[k], y=float(s.values[k]), text=f"Peak {usd(s.values[k])}", showarrow=True, arrowhead=0, arrowcolor=_c("muted"), ax=0, ay=-22,
                       font=dict(size=11, color=_c("ink_soft")), bgcolor="rgba(0,0,0,0)")
    fig.update_xaxes(tickformat="%b %Y", nticks=10)
    fig.update_yaxes(rangemode="tozero")
    return style_figure(fig, legend=False)


def fig_lines_years(years, series: dict[str, tuple], kind: str = "usd", legend: bool = True) -> go.Figure:
    """Annual line chart with visible markers; kind: 'usd' (K/M/B tooltip), 'num' (count), 'usd2' (US$ per kg)."""
    years = [str(int(y)) for y in years]
    if not years:
        return empty_figure()
    fig = go.Figure()
    for name, (vals, color) in series.items():
        vals = list(vals)
        if kind == "usd":
            kw = dict(customdata=usd_list(vals), hovertemplate="<b>%{x}</b><br>" + name + ": %{customdata}<extra></extra>")
        elif kind == "usd2":
            kw = dict(hovertemplate="<b>%{x}</b><br>" + name + ": US$%{y:,.2f}/kg<extra></extra>")
        else:
            kw = dict(hovertemplate="<b>%{x}</b><br>" + name + ": %{y:,.0f}<extra></extra>")
        fig.add_trace(go.Scatter(x=years, y=vals, name=name, mode="lines+markers", line=dict(color=color, width=4),
                                 marker=dict(size=11, color=color, line=dict(color=_c("ring"), width=2)), **kw))
    fig.update_xaxes(type="category")
    fig.update_yaxes(rangemode="tozero")
    return style_figure(fig, legend=legend and len(series) > 1)


def fig_donut(labels, values, center_value: str, center_caption: str, colors: list[str]) -> go.Figure:
    """Ring that fills its box: bold % inside each slice (>= 4 %), big value in the hole; the legend is rendered beside it by donut_card()."""
    values = [float(v) for v in values]
    total = sum(values)
    if not len(labels) or total <= 0:
        return empty_figure()
    pct = [v / total * 100 for v in values]
    fig = go.Figure(go.Pie(
        labels=[str(l) for l in labels], values=values, hole=.6, sort=False, direction="clockwise", domain=dict(x=[0, 1], y=[0, 1]),
        text=[f"<b>{p:.1f}%</b>" if p >= 4 else "" for p in pct], textinfo="text", textposition="inside", insidetextorientation="horizontal",
        textfont=dict(size=14, family=FONT, color=["#000000" if _luma(col) > 150 else "#FFFFFF" for col in colors]),
        marker=dict(colors=colors, line=dict(color=_c("ring"), width=2.5)), customdata=usd_list(values),
        hovertemplate="<b>%{label}</b><br>%{customdata} · %{percent}<extra></extra>"))
    fig.add_annotation(text=f"<b>{center_value}</b>", x=.5, y=.56, xref="paper", yref="paper", showarrow=False, font=dict(size=24, color=_c("ink"), family=FONT))
    fig.add_annotation(text=center_caption, x=.5, y=.40, xref="paper", yref="paper", showarrow=False, font=dict(size=12, color=_c("muted"), family=FONT))
    style_figure(fig, legend=False)
    return fig.update_layout(margin=dict(l=2, r=2, t=2, b=2), showlegend=False)


def fig_hbar(labels, values, color: str, extra=None, ticks=None) -> go.Figure:
    """Single-series horizontal ranking bar (largest on top). labels = full names (tooltip); ticks = short axis labels."""
    labels, values = list(labels), list(values)
    if not labels:
        return empty_figure()
    fig = go.Figure(go.Bar(
        x=values, y=list(ticks) if ticks is not None else [short(l, 26) for l in labels], orientation="h", marker=dict(color=color, cornerradius=6),
        text=usd_list(values), textposition="outside", cliponaxis=False, textfont=dict(size=11, color=_c("ink_soft")),
        customdata=[[str(l), usd(values[i]), (extra[i] if extra else "")] for i, l in enumerate(labels)],
        hovertemplate="<b>%{customdata[0]}</b><br>Value: %{customdata[1]}<br>%{customdata[2]}<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    if max(values) > 0:
        fig.update_xaxes(range=[0, max(values) * 1.42])
    return style_figure(fig, legend=False, value_axis="x").update_layout(bargap=0.3)


def fig_hbar_pairs(labels, imp, exp) -> go.Figure:
    """Grouped horizontal bars Imports vs Exports."""
    labels, imp, exp = list(labels), list(imp), list(exp)
    if not labels:
        return empty_figure()
    ylab = [short(l, 24) for l in labels]
    fig = go.Figure()
    for name, vals, color in (("Imports", imp, _c("import")), ("Exports", exp, _c("export"))):
        fig.add_trace(go.Bar(y=ylab, x=vals, name=name, orientation="h", marker=dict(color=color, cornerradius=5),
                             customdata=np.column_stack([[str(l) for l in labels], usd_list(vals)]),
                             hovertemplate="<b>%{customdata[0]}</b><br>" + name + ": %{customdata[1]}<extra></extra>"))
    fig.update_layout(barmode="group", bargap=0.28, bargroupgap=0.08)
    fig.update_yaxes(autorange="reversed")
    return style_figure(fig, legend=True, value_axis="x")


def _map_scales() -> dict:
    if THEME == "dark":
        return {"Import": [[0, "#3A2A08"], [.5, "#C98410"], [1, "#FFD27A"]], "Export": [[0, "#2A3658"], [.5, "#9FB0D0"], [1, "#FFFFFF"]],
                "Total": [[0, "#3A2A08"], [.5, "#FCA311"], [1, "#FFFFFF"]]}
    return {"Import": [[0, "#FBE6CB"], [.5, "#DA8C3E"], [1, "#8F4C0C"]], "Export": [[0, "#D3EAF7"], [.5, "#1D90CF"], [1, "#0B4F7C"]],
            "Total": [[0, "#DCE3EA"], [.5, "#5E86A6"], [1, "#001C30"]]}


def fig_map(t: pd.DataFrame, metric: str) -> go.Figure:
    """World choropleth: Import = gold/orange, Export = white/blue; Egypt outlined | خريطة العالم."""
    if t.empty or "ISO" not in t.columns:
        return empty_figure("Partner ISO3 codes are unavailable.")
    valid = t["ISO"].astype(str).str.fullmatch(r"[A-Z]{3}", na=False) & (t[metric] > 0)
    skipped = int(((t[metric] > 0) & ~valid).sum())
    t = t[valid]
    if t.empty:
        return empty_figure("No valid ISO3 country codes in the selection.")
    z = t[metric]
    share = z / z.sum() * 100
    custom = np.column_stack([z.map(usd), share.map(lambda v: pct_text(v, False)), t["Products"].map(lambda v: f"{int(v):,}")])
    fig = go.Figure()
    fig.add_trace(go.Choropleth(
        locations=t["ISO"], z=z, text=t["Country"], customdata=custom, colorscale=_map_scales()[metric],
        marker_line_color=_c("map_line"), marker_line_width=.6, showscale=bool(z.max() - z.min() > 0.02 * z.max()),
        colorbar=dict(thickness=9, len=.5, x=.015, xanchor="left", y=.3, tickfont=dict(size=10, color=_c("ink_soft")), exponentformat="B", outlinewidth=0),
        hovertemplate="<b>%{text}</b><br>Value: %{customdata[0]}<br>Share: %{customdata[1]}<br>Products: %{customdata[2]}<extra></extra>"))
    fig.add_trace(go.Choropleth(locations=["EGY"], z=[1], showscale=False, colorscale=[[0, _c("home")], [1, _c("home")]], text=["Egypt (reporter)"],
                                hovertemplate="<b>%{text}</b><extra></extra>", marker_line_color=_c("filter"), marker_line_width=1.6))
    fig.update_geos(showframe=False, showcoastlines=False, projection_type="natural earth", bgcolor="rgba(0,0,0,0)", showland=True, landcolor=_c("land"),
                    showcountries=True, countrycolor=_c("map_line"), countrywidth=.5, showocean=False, showlakes=False, lataxis_range=[-57, 84], lonaxis_range=[-168, 190])
    fig.update_layout(margin=dict(l=0, r=0, t=0, b=0))
    if skipped:
        fig.add_annotation(text=f"{skipped} partner(s) without a valid ISO3 code are not drawn", x=1, y=0, xref="paper", yref="paper", xanchor="right",
                           yanchor="bottom", showarrow=False, font=dict(size=10, color=_c("muted")))
    return style_figure(fig, legend=False)


def fig_balance(ct: pd.DataFrame, n: int = 5) -> go.Figure:
    """Trade balance (Exports − Imports) with a 'Country' name column; surplus = export colour, deficit = import colour."""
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
        customdata=np.column_stack([d["Country"], usd_list(d["Balance"]), usd_list(d["Import"]), usd_list(d["Export"])]),
        hovertemplate="<b>%{customdata[0]}</b><br>Balance: %{customdata[1]}<br>Imports: %{customdata[2]}<br>Exports: %{customdata[3]}<extra></extra>"))
    fig.update_yaxes(autorange="reversed")
    fig.add_vline(x=0, line_color=_c("ink_soft"), line_width=1)
    return style_figure(fig, legend=False, value_axis="x").update_layout(bargap=0.25)


def fig_movers(gi: pd.DataFrame, ge: pd.DataFrame, n: int = 5) -> go.Figure:
    """Fastest growing import / export items (table with Country(name), Growth), latest year vs previous."""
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


def fig_fx_main(m: pd.DataFrame, fx_y: pd.Series) -> go.Figure:
    """MAIN exchange-rate chart: USD/EGP monthly (thick line + markers), annual averages as dotted steps, own labelled axis."""
    x = pd.to_datetime(m.index.astype(str) + "-01")
    fig = go.Figure()
    year_of = m.index.str.slice(0, 4)
    for k, (yr, avg) in enumerate(fx_y.items()):
        idx = np.where(year_of == yr)[0]
        fig.add_trace(go.Scatter(x=[x[idx[0]], x[idx[-1]] + pd.offsets.MonthEnd(0)], y=[avg, avg], mode="lines", name="Annual average", legendgroup="avg", showlegend=(k == 0),
                                 line=dict(color=_c("import"), width=2, dash="dot"), hovertemplate=f"<b>{yr} average</b>: {avg:,.2f} EGP per US$<extra></extra>"))
    fig.add_trace(go.Scatter(x=x, y=m["FX"], name="USD/EGP (monthly)", mode="lines+markers", line=dict(color=_c("fx"), width=3.8),
                             marker=dict(size=7, color=_c("fx"), line=dict(color=_c("ring"), width=1.5)),
                             hovertemplate="<b>%{x|%b %Y}</b><br>EGP per US$: %{y:,.2f}<extra></extra>"))
    last = float(m["FX"].iloc[-1])
    fig.add_annotation(x=x[-1], y=last, text=f"<b>{last:,.2f}</b>", showarrow=True, arrowhead=0, arrowcolor=_c("muted"), ax=-34, ay=-30,
                       font=dict(size=13, color=_c("ink")), bgcolor=_c("tip_bg"), bordercolor=_c("filter"), borderwidth=1, borderpad=3)
    lo, hi = float(m["FX"].min()), float(m["FX"].max())
    pad = max((hi - lo) * .08, .5)
    fig.update_xaxes(tickformat="%b %Y", nticks=12, title=dict(text="Month", font=dict(size=12, color=_c("ink_soft"))))
    fig.update_yaxes(exponentformat="none", range=[max(lo - pad, 0), hi + pad], tickformat=",.0f",
                     title=dict(text="USD/EGP  (EGP per 1 US$)", font=dict(size=12, color=_c("ink_soft"))))
    fig.update_layout(hovermode="x unified")
    return style_figure(fig).update_layout(margin=dict(l=4, r=12, t=30, b=4))


def fig_fx_trade(m: pd.DataFrame) -> go.Figure:
    """Imports & exports (left axis, translucent bars) vs USD/EGP (right axis, bold line drawn on top)."""
    x = pd.to_datetime(m.index.astype(str) + "-01")
    fig = go.Figure()
    fig.add_trace(go.Bar(x=x, y=m["Import"], name="Imports (left)", marker=dict(color=rgba(_c("import"), .62)), customdata=usd_list(m["Import"]),
                         hovertemplate="Imports: %{customdata}<extra></extra>"))
    fig.add_trace(go.Bar(x=x, y=m["Export"], name="Exports (left)", marker=dict(color=rgba(_c("export_line"), .42)), customdata=usd_list(m["Export"]),
                         hovertemplate="Exports: %{customdata}<extra></extra>"))
    fig.add_trace(go.Scatter(x=x, y=m["FX"], name="USD/EGP (right)", mode="lines+markers", yaxis="y2", line=dict(color=_c("fx"), width=3.6),
                             marker=dict(size=5, color=_c("fx")), hovertemplate="USD/EGP: %{y:,.2f}<extra></extra>"))
    fig.update_layout(barmode="group", bargap=0.25, hovermode="x unified",
                      yaxis2=dict(overlaying="y", side="right", showgrid=False, tickfont=dict(size=11, color=_c("ink")), automargin=True, tickformat=",.0f", exponentformat="none",
                                  title=dict(text="USD/EGP", font=dict(size=12, color=_c("ink")))))
    fig.update_xaxes(tickformat="%b %Y", nticks=12)
    fig.update_yaxes(title=dict(text="Trade value (US$)", font=dict(size=12, color=_c("ink_soft"))), rangemode="tozero")
    return style_figure(fig).update_layout(margin=dict(l=4, r=4, t=30, b=4))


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
FILTER_KEYS = ["flt_year", "flt_from", "flt_to", "flt_country", "flt_cat", "flt_product"]

# Card heights (design px) per page. Rows are 24px apart; every layout adds up to the 741px body.
_FLOW_GEO = {"fl_monthly": 372, "fl_map": 372, "fl_trend": 345, "fl_cshare": 345, "fl_catshare": 345}
GEOMETRY: dict[str, dict[str, int]] = {
    "Overview": {"ov_months": 372, "ov_mix": 372, "ov_annual": 345, "ov_partners": 358, "ov_products": 359},
    "Import": _FLOW_GEO, "Export": _FLOW_GEO,
    "Countries": {"ct_bars": 372, "ct_map": 372, "ct_share": 345, "ct_ins": 345, "ct_bal": 345, "ct_mov": 345},
    "Products": {"pr_cat": 212, "pr_bal": 212, "pr_growth": 212, "pr_map": 212, "pr_imp": 212, "pr_exp": 212, "pr_trend": 269, "pr_share": 269, "pr_opp": 269},
    "Exchange Rate": {"fx_main": 375, "fx_trade": 342, "fx_scatter": 200, "fx_rec": 517},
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
    """Title + four filters (Year · Period · Country · Category/HS) + reset; returns the active Flt | العنوان والفلاتر."""
    ss = st.session_state
    ys = years_in(model)
    months = sorted(model["Year_Month"].dropna().unique()) if "Year_Month" in model else []
    countries, _ = ranked_names(str(DATA_DIR))
    cat_opts = category_options(str(DATA_DIR))                      # names come straight from the Category dimension table

    # Drop stale selections that no longer exist (e.g. after the CSVs change) | مسح الاختيارات القديمة.
    for key, valid in (("flt_year", set(ys)), ("flt_country", set(countries)), ("flt_cat", set(cat_opts))):
        if key in ss:
            ss[key] = [x for x in ss[key] if x in valid]
    sel_cats = tuple(ss.get("flt_cat", []))
    hs_opts = hs_options(str(DATA_DIR), sel_cats)                   # HS list follows the selected categories
    if "flt_product" in ss:
        ss["flt_product"] = [x for x in ss["flt_product"] if x in set(hs_opts)]
    lo_s, hi_s = ss.get("flt_from"), ss.get("flt_to")
    period_on = bool(months and lo_s and hi_s and not (min(lo_s, hi_s) == months[0] and max(lo_s, hi_s) == months[-1]))

    with st.container(key="hdr"):
        cols = st.columns([1.12, 1, 1, 1, 1, .46], gap="small", vertical_alignment="center")
        with cols[0]:
            st.html(f'<div class="htitle">{PROJECT_SHORT}</div><div class="hsub">{esc(PAGE_SUB[page])}</div>')
        with cols[1]:
            with st.popover(_label("Year", sorted(ss.get("flt_year", []))), width="stretch"):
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
            picked_hs = [p.split(" · ")[0] for p in ss.get("flt_product", [])]
            lab_c = _label("Category", ss.get("flt_cat", []), "All") + (f" · {len(picked_hs)} HS" if picked_hs else "")
            with st.popover(lab_c, width="stretch"):
                if cat_opts:
                    st.multiselect("Product category (from the Category table)", cat_opts, key="flt_cat", placeholder="All categories")
                else:
                    st.caption("No Category table / Category_Name found in the data — category filter unavailable.")
                st.multiselect("HS product (optional, follows the selected categories)", hs_opts, key="flt_product", placeholder="All HS products — search by code or name")
                note = hs_status(TABLES, model)
                if note:
                    st.warning(note)
        with cols[5]:
            st.button("↺ Reset", key="reset_all", on_click=reset_filters, width="stretch")

    lo, hi = ss.get("flt_from"), ss.get("flt_to")
    if lo and hi and months:
        lo, hi = sorted([lo, hi])
        if lo == months[0] and hi == months[-1]:
            lo = hi = None
    else:
        lo = hi = None
    codes = tuple(p.split(" · ")[0] for p in ss.get("flt_product", []))
    return Flt(tuple(sorted(ss.get("flt_year", []))), lo, hi, tuple(ss.get("flt_country", [])), codes, tuple(ss.get("flt_cat", [])))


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
                    st.markdown("**Items (HS code) link**")
                    rep = items_link_report(TABLES, MODEL)
                    st.dataframe(rep.assign(status=np.where(rep["ok"], "✔", "✖"))[["status", "check", "result"]], hide_index=True, width="stretch", height=250)
                    st.markdown("**First 3 items in Dim_Items (as read by the app)**")
                    st.dataframe(items_preview(TABLES, 3), hide_index=True, width="stretch")
                    for note in TABLES.get("_notes", pd.DataFrame({"note": []}))["note"]:
                        st.info(note)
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
                tot = imp + exp
                donut_card("ov_mix", "Trade Composition", "Share of total trade value", ["Imports", "Exports"], [imp, exp],
                           money(tot) if tot else "—", "total trade", stack=True, colors=[_c("import"), _c("export")])
            with card("ov_annual", "Annual Imports vs Exports Trend", "Total value per year"):
                an = v.annual
                show(fig_lines_years(an.index, {"Imports": (an["Import"].values, _c("import")), "Exports": (an["Export"].values, _c("export_line"))}) if not an.empty
                     else empty_figure(), "ov_annual")
        with right:
            with card("ov_partners", "Top Trading Partners", "Imports vs Exports · top 6 by total trade"):
                p = v.pairs("partnerDesc", 6)
                show(fig_hbar_pairs(p.index.astype(str), p["Import"], p["Export"]) if not p.empty else empty_figure(), "ov_partners")
            if v.has_cat:   # categories come from the Category dimension (NOT individual HS6 items)
                with card("ov_products", "Top Traded Categories", "Imports vs Exports · top 6 product categories"):
                    p = v.pairs("Category_Name", 6)
                    show(fig_hbar_pairs(p.index.astype(str), p["Import"], p["Export"]) if not p.empty else empty_figure(), "ov_products")
            else:
                with card("ov_products", "Top Traded Products (HS)", "Category table unavailable · top 6 HS products"):
                    p = v.pairs("cmdCode", 6)
                    show(fig_hbar_pairs(hs_labels(df, p.index)[0], p["Import"], p["Export"]) if not p.empty else empty_figure(), "ov_products")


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
        a, b = st.columns([700, 814], gap="small")
        with a:
            if v.has_cat:
                with card("fl_monthly", f"Monthly {word} Value by Category", "Top 6 categories · US$ per month"):
                    show(fig_cat_lines(v.cat_monthly(flow, 6)), f"{flow}_monthly")
            else:   # no Category table in the data: show the total instead of inventing categories
                with card("fl_monthly", f"Monthly {word} Value", "Category table unavailable · total US$ per month"):
                    show(fig_monthly_trend(v.monthly[flow], flow), f"{flow}_monthly")
        with b:
            conc = (f"Top {'supplier' if is_imp else 'market'}: {top_name} {top_pct:.1f}% · HHI {h:,.0f} ({level} concentration)" if tot > 0 else "No data")
            with card("fl_map", f"{word} Value by {'Partner' if is_imp else 'Destination'} Country", conc):
                show(fig_map(ct, flow), f"{flow}_map")
        c1, c2, c3 = st.columns([690, 410, 390], gap="small")
        with c1:
            with card("fl_trend", f"Monthly {word} Trend – Historical Performance", "Every month of the selected period · US$ (K = thousand, M = million, B = billion)"):
                show(fig_monthly_trend(v.monthly[flow], flow), f"{flow}_trend")
        with c2:
            labels, values = v.country_share(flow, 5)
            donut_card("fl_cshare", f"{word} Share by Country", "Top 5 partners + others", labels, values, money(sum(values)), f"total {word.lower()}s", ring=56)
        with c3:
            labels, values, basis = v.composition(flow, 5)
            donut_card("fl_catshare", f"{word} Share by {basis or 'Category'}", f"Top 5 {(basis or 'category').lower()} + others", labels, values,
                       money(sum(values)), f"total {word.lower()}s", ring=54)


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
                    for col, nm, color in (("Import", "Imports", _c("import")), ("Export", "Exports", _c("export"))):
                        fig.add_trace(go.Bar(x=[short(n, 12) for n in names], y=p[col], name=nm, marker=dict(color=color, cornerradius=5),
                                             customdata=np.column_stack([names, usd_list(p[col])]),
                                             hovertemplate="<b>%{customdata[0]}</b><br>" + nm + ": %{customdata[1]}<extra></extra>"))
                    fig.update_layout(barmode="group", bargap=0.2, bargroupgap=0.05)
                    fig.update_xaxes(tickangle=-30)
                    show(style_figure(fig), "ct_bars")
        with b:
            with card("ct_map", "Trade Value by Country", "Geographic distribution · color = trade value · Egypt outlined"):
                metric = st.segmented_control("Map metric", ["Total", "Imports", "Exports"], default="Total", key="ct_map_metric", label_visibility="collapsed") or "Total"
                col = {"Total": "Total", "Imports": "Import", "Exports": "Export"}[metric]
                show(fig_map(ct, col), "ct_map")
        c1, c2, c3, c4 = st.columns([440, 340, 350, 348], gap="small")
        with c1:
            labels, values = v.share(ct.set_index("Country") if has else ct, "Total", 5)
            donut_card("ct_share", "Trade Share by Country", "Top 5 countries by total trade + others", labels, values, money(sum(values)), "total trade", ring=58)
        with c2:
            with card("ct_ins", "Country Insights", "Computed from the current selection"):
                bullets(country_insights(v))
        with c3:
            with card("ct_bal", "Trade Balance by Country", "Export surplus vs import deficit"):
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
        return ", ".join(words3(x) or "—" for x in frame.nlargest(n, col)["Description"]) or "—"

    return [f"{len(dep)} high-import, concentrated or low-export products → substitution review. Top: {names(dep, 'Import')}.",
            f"{len(pot)} growing-export products → scale-up. Top: {names(pot, 'Export')}.",
            f"{len(dec)} large declining exports → investigate. Top: {names(dec, 'Export')}."]


def hs_notice():
    """Shown instead of an empty HS chart: why products are missing + the first 3 rows of Dim_Items as the app reads them."""
    why = hs_status(TABLES, MODEL) or "HS codes did not reach the selected data."
    prev = items_preview(TABLES, 3)
    rows = "".join(f"<li><b>{esc(r['HS code'])}</b> · {esc(r['Name (first 3 words)'] or '—')}</li>" for _, r in prev.iterrows()) if len(prev) else ""
    st.html(f'<div class="ins-list"><div class="card-note" style="color:var(--neg);font-weight:700">Products (Dim_Items) are not linked to the Fact table.</div>'
            f'<div class="card-note">{esc(why)}</div>' + (f'<div class="card-note" style="margin-top:6px"><b>First 3 items found in Dim_Items:</b></div><ul class="ins-list">{rows}</ul>' if rows else
            '<div class="card-note">Dim_Items.csv was not found in the data folder.</div>') + '</div>')


def hs_bar(v: View, t: pd.DataFrame, color: str, key: str):
    """HS ranking: axis = 'code · first 3 words of the item name', tooltip = full name | أول 3 كلمات من الاسم."""
    if not v.has_hs:
        hs_notice()
        return
    if not len(t):
        show(empty_figure(), key)
        return
    ticks, full = hs_labels(v.df, t["cmdCode"])
    show(fig_hbar(full, t["Value"], color, [weight_hint(w) for w in t["Weight"]], ticks=ticks), key)


def _bal_table(ct: pd.DataFrame) -> pd.DataFrame:
    """Category table in the shape fig_balance expects (name column called 'Country')."""
    return ct.rename_axis("Country").reset_index() if not ct.empty else ct


def render_products(v: View):
    """Category-level analysis (Category dimension) + individual product / HS6 analysis, in one 3×3 grid."""
    df, pm, cat = v.df, v.pm, v.cat_table
    imp_p, exp_p = nunique(v.imp_df, "cmdCode", "Item_ID"), nunique(v.exp_df, "cmdCode", "Item_ID")
    tot_val = float(df["primaryValue"].sum()) if "primaryValue" in df else 0.0
    top_row = top_table(df, "cmdCode", 1)
    top_name = hs_labels(df, top_row["cmdCode"])[0][0] if len(top_row) and v.has_hs else "—"
    n_cat = int((cat["Total"] > 0).sum()) if v.has_cat and not cat.empty else 0
    top_cat = cat["Total"].idxmax() if n_cat else None
    base = cat["Total"] if n_cat else (pm["Total"] if not pm.empty else pd.Series(dtype=float))
    h = hhi(base[base > 0]) if len(base) and (base > 0).any() else np.nan
    top3 = base.nlargest(3).sum() / base.sum() * 100 if len(base) and base.sum() > 0 else np.nan
    kpi_cards([
        ("▤", "Product Categories", f"{n_cat:,}" if v.has_cat else "—", "With trade" if v.has_cat else "No Category table", None),
        ("▦", "HS Products", f"{nunique(df, 'cmdCode', 'Item_ID'):,}", f"{imp_p:,} imp. · {exp_p:,} exp.", None),
        ("★", "Top Category", short(top_cat, 26) if top_cat is not None else "—",
         f"{money(cat.loc[top_cat, 'Total'])} · {cat.loc[top_cat, 'Total'] / tot_val * 100:.1f}%" if top_cat is not None and tot_val else "no data", None),
        ("◆", "Top Product (HS)", top_name, f"{money(top_row['Value'].iloc[0])} · {top_row['Value'].iloc[0] / tot_val * 100:.1f}%" if len(top_row) and tot_val and v.has_hs else ("HS not linked · see Data quality" if not v.has_hs else "no data"), None),
        ("◎", "Concentration (HHI)", f"{h:,.0f}" if np.isfinite(h) else "—", f"Top 3 {'categories' if n_cat else 'products'} = {top3:.1f}%" if np.isfinite(top3) else "needs data", None),
    ])
    no_cat = "Category table unavailable"
    with st.container(key="body"):
        a, b, c = st.columns(3, gap="small")
        with a:
            with card("pr_cat", "Imports vs Exports by Category", "Top 6 categories by total trade"):
                p = v.pairs("Category_Name", 6) if v.has_cat else None
                show(fig_hbar_pairs(p.index.astype(str), p["Import"], p["Export"]) if p is not None and not p.empty else empty_figure(no_cat), "pr_cat")
        with b:
            with card("pr_bal", "Trade Balance by Category", "Exports − Imports · top surpluses / deficits"):
                show(fig_balance(_bal_table(cat), 4) if v.has_cat else empty_figure(no_cat), "pr_bal")
        with c:
            with card("pr_growth", "Category Growth (YoY)", "Latest year vs previous, same months"):
                gi, ge = (v.cat_growth("Import"), v.cat_growth("Export")) if v.has_cat else (empty_growth(), empty_growth())
                show(fig_movers(gi, ge, 3) if v.has_cat else empty_figure(no_cat), "pr_growth")
        a, b, c = st.columns(3, gap="small")
        with a:
            with card("pr_map", "Partner Countries", "Where the selection is traded · color = value"):
                metric = st.segmented_control("Map metric", ["Total", "Imports", "Exports"], default="Total", key="pr_map_metric", label_visibility="collapsed") or "Total"
                show(fig_map(v.ctable, {"Total": "Total", "Imports": "Import", "Exports": "Export"}[metric]), "pr_map")
        with b:
            t = top_table(v.imp_df, "cmdCode", 5)
            with card("pr_imp", "Top Imported Products (HS)", "Dim_Items · HS code + first 3 words of the name"):
                hs_bar(v, t, _c("import"), "pr_imp")
        with c:
            t = top_table(v.exp_df, "cmdCode", 5)
            with card("pr_exp", "Top Exported Products (HS)", "Dim_Items · HS code + first 3 words of the name"):
                hs_bar(v, t, _c("export"), "pr_exp")
        a, b, c = st.columns(3, gap="small")
        with a:
            with card("pr_trend", "Annual Trend", "Imports vs Exports"):
                view = st.segmented_control("Trend view", ["Value", "Products", "Per kg"], default="Value", key="pr_trend_view", label_visibility="collapsed") or "Value"
                an = v.annual
                if view == "Value":
                    fig = fig_lines_years(an.index, {"Imports": (an["Import"].values, _c("import")), "Exports": (an["Export"].values, _c("export_line"))}) if not an.empty else empty_figure()
                elif view == "Products":
                    act = _yearly_flow(df, "products")
                    fig = (fig_lines_years(act.index, {"Imports": (act["Import"].values, _c("import")), "Exports": (act["Export"].values, _c("export_line"))}, kind="num")
                           if act is not None and len(act) else empty_figure())
                else:
                    kg = _yearly_flow(df, "kg")
                    fig = (fig_lines_years(kg.index, {"Imports": (kg["Import"].values, _c("import")), "Exports": (kg["Export"].values, _c("export_line"))}, kind="usd2")
                           if kg is not None and len(kg) else empty_figure("Net weight is not available."))
                show(fig, "pr_trend")
        with b:
            labels, values = v.share(cat, "Total", 5) if v.has_cat else ([], [])
            donut_card("pr_share", "Trade Share by Category", "Top 5 categories by total trade + others", labels, values, money(sum(values)), "total trade", ring=42)
        with c:
            with card("pr_opp", "Opportunities (HS products)", "Growth & investment screening"):
                bullets(opportunity_items(v))
                st.html('<div class="card-note">Screening aids, not forecasts.</div>')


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
    m = v.fx
    if m is None:
        kpi_cards([("⇄", "Latest Exchange Rate", "—", "unavailable", None), ("◷", "Annual Average", "—", "unavailable", None), ("◁", "Previous Year", "—", "unavailable", None),
                   ("Δ", "Annual Change", "—", "unavailable", None), ("%", "Avg Inflation Rate", "—", "unavailable", None)])
        with st.container(key="body"):
            st.warning("Exchange-rate data is missing for this selection. Required: the rates table (Dim_rate.csv) with a monthly date and Exchange_Rate (EGP per USD), "
                       "linked to the Fact table through Rate_ID. No exchange rates were invented.")
        return
    year_of = m.index.str.slice(0, 4)
    fx_y = m["FX"].groupby(year_of).mean()                      # annual average USD/EGP
    ly = fx_y.index[-1]
    n_months = int((year_of == ly).sum())
    has_prev = len(fx_y) > 1
    prev_y = fx_y.index[-2] if has_prev else None
    ann_chg = (fx_y.iloc[-1] / fx_y.iloc[-2] - 1) * 100 if has_prev else np.nan
    infl_m = df.groupby("Year_Month")["Inflation_Rate"].mean() if "Inflation_Rate" in df.columns and df["Inflation_Rate"].notna().any() else None
    if infl_m is not None and infl_m.dropna().size:
        raw = float(infl_m.reindex(m.index).mean())
        ratio = bool(infl_m.abs().max() <= 1)
        infl_txt, infl_note = (f"{raw * 100:,.2f}%", "Inflation_Rate × 100") if ratio else (f"{raw:,.2f}%", "Monthly mean")
    else:
        infl_txt, infl_note = "—", "Inflation_Rate not in the data"
    kpi_cards([
        ("⇄", "Latest Exchange Rate", f"{m['FX'].iloc[-1]:,.2f}", f"EGP per US$ · {month_label(m.index[-1])}", None),
        ("◷", "Annual Average", f"{fx_y.iloc[-1]:,.2f}", f"{ly} average" + (f" · {n_months} months" if n_months < 12 else ""), None),
        ("◁", "Previous Year", f"{fx_y.iloc[-2]:,.2f}" if has_prev else "—", f"{prev_y} average" if has_prev else "needs two years", None),
        ("Δ", "Annual Change", pct_text(ann_chg), f"vs {prev_y}" + (" · EGP weaker" if ann_chg > 0 else " · EGP stronger" if ann_chg < 0 else "") if has_prev else "needs two years",
         tone_of(-ann_chg) if np.isfinite(ann_chg) else None),
        ("%", "Avg Inflation Rate", infl_txt, infl_note, None),
    ])
    chg = m[["Import", "Export", "FX"]].pct_change().replace([np.inf, -np.inf], np.nan) * 100
    ins, rec = fx_text(v, m, fx_y, infl_m)
    with st.container(key="body"):
        left, right = st.columns([1100, 414], gap="small")
        with left:
            with card("fx_main", "USD/EGP Exchange Rate — Monthly", "EGP per 1 US$ · dotted lines = annual average · hover for exact values"):
                show(fig_fx_main(m, fx_y), "fx_main")
            with card("fx_trade", "Imports, Exports & Exchange Rate", "Trade value in US$ (bars, left axis) vs USD/EGP (line, right axis)"):
                show(fig_fx_trade(m), "fx_trade")
        with right:
            fig, sub = fig_fx_scatter(chg)
            with card("fx_scatter", "Monthly FX Impact", sub or "Monthly % changes · association, not causation"):
                show(fig, "fx_scatter")
            with st.container(key="c_fx_rec"):
                st.html('<div class="rec-t">Recommendations</div><div class="rec-grid"><div class="rec-h">Key insights (observed)</div>'
                        f'<ul class="rec-list">{"".join(f"<li>{esc(i)}</li>" for i in ins[:3]) or "<li>Not enough data in the current selection.</li>"}</ul>'
                        f'<div class="rec-h">Recommended actions (rule-based)</div><ul class="rec-list act">{"".join(f"<li>{esc(i)}</li>" for i in rec[:3])}</ul></div>')


# =============================================================================
# 14. PAGE 1 — INTRODUCTION | المقدمة
# =============================================================================
AVATAR_SVG = ""  # the avatar silhouette is drawn with CSS (the HTML sanitizer strips inline SVG)


def render_intro():
    water, ship = asset_uri("hero_water.jpg"), asset_uri("ship.png")
    if water and ship:   # animated scene: water plate + ship sprite sailing left -> right, easing to a stop under the logos
        bg = f'<div class="clip"><div class="scene"><img class="bg" src="{water}" alt=""><img class="ship" src="{ship}" alt=""></div></div>'
    else:                # fallback: the static banner
        hero = asset_uri("hero.jpg")
        bg = f'<div class="clip"><div class="scene"><img class="bg" src="{hero}" alt=""></div></div>' if hero else ""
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
            VIEW = get_view(str(DATA_DIR), (FLT.years, FLT.lo, FLT.hi, FLT.countries, FLT.products, FLT.categories))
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

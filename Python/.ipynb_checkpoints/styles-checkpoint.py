import streamlit as st
from config import THEME

CSS_VARS = f"""
:root {{
  --navy:{THEME['navy']}; --ocean:{THEME['ocean']}; --blue:{THEME['blue']};
  --sky:{THEME['sky']}; --mist:{THEME['mist']}; --ink:{THEME['ink']};
  --muted:{THEME['muted']}; --page:{THEME['page']};
  --gold:{THEME['sky']}; --teal:{THEME['ocean']};
}}
"""

CSS_BODY = """
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

html, body, .stApp, [data-testid="stAppViewContainer"] { font-family: Inter, sans-serif !important; }
[data-testid="stHeader"], footer { display:none !important; }
.stApp, [data-testid="stAppViewContainer"] { background: var(--page) !important; }
[data-testid="stAppViewContainer"] { overflow:hidden !important; }

/* ---------- Layout: sidebar fixed on the right ---------- */
section[data-testid="stSidebar"] {
  display:block !important; position:fixed !important;
  top:0 !important; right:0 !important; left:auto !important; bottom:0 !important;
  width:230px !important; min-width:230px !important; max-width:230px !important;
  height:100vh !important; transform:none !important; visibility:visible !important;
  z-index:999999 !important; overflow-y:auto !important; overflow-x:hidden !important;
  background:
    radial-gradient(circle at 100% 0%, rgba(96,193,229,.16), transparent 38%),
    linear-gradient(180deg, #1B365D 0%, #142B4D 100%) !important;
  border-left:1px solid rgba(255,255,255,.06);
  box-shadow:-10px 0 30px rgba(27,54,93,.18);
}
section[data-testid="stSidebar"] > div { width:100% !important; height:100% !important; background:transparent !important; }
[data-testid="stSidebarCollapseButton"], [data-testid="stSidebarHeader"] button {
  position:fixed !important; top:8px !important; right:12px !important; left:auto !important; z-index:1000000 !important;
}
[data-testid="stMain"] {
  margin-right:230px !important; margin-left:0 !important; width:calc(100% - 230px) !important;
  height:100vh !important; min-height:100vh !important;
  overflow-y:auto !important; overflow-x:hidden !important; background:var(--page) !important;
}
[data-testid="stMainBlockContainer"], .block-container { max-width:1690px; padding:.7rem 1.1rem .6rem 1.1rem !important; }
[data-testid="stMain"] [data-testid="stVerticalBlock"] { gap:.5rem !important; }

/* ---------- Sidebar ---------- */
[data-testid="stSidebar"] [data-testid="stVerticalBlock"] { gap:.4rem !important; }
[data-testid="stSidebar"] * { color:#fff; }
[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p { color:#C9D8E2; }
[data-testid="stSidebar"] hr { border-color:rgba(255,255,255,.10) !important; margin:.7rem 0 !important; }
[data-testid="stSidebar"] h3 {
  color:#8FA6B6 !important; font-size:11px !important; font-weight:700 !important;
  letter-spacing:1.6px; text-transform:uppercase; margin:.2rem 0 0 0 !important;
}
.side-brand { display:flex; align-items:center; gap:12px; padding:6px 2px 2px 2px; }
.side-brand img, .side-brand .mono {
  width:46px; height:46px; border-radius:13px; object-fit:contain; background:#fff; padding:4px; flex-shrink:0;
}
.side-brand .mono {
  display:flex; align-items:center; justify-content:center; font-weight:800; font-size:16px;
  color:#1B365D !important; background:linear-gradient(135deg,#A0E0EF,#60C1E5); padding:0;
}
.side-brand .t { font-weight:800; font-size:17px; letter-spacing:.8px; color:#fff; line-height:1.1; }
.side-brand .s { font-size:9.5px; letter-spacing:1.3px; color:#8FA6B6 !important; font-weight:600; margin-top:3px; }

[data-testid="stSidebar"] .stButton > button {
  width:100%; min-height:40px; padding:.45rem .85rem; justify-content:flex-start; text-align:left;
  border:1px solid transparent; background:transparent; color:#D5E2EA; border-radius:11px;
  font-size:13px; font-weight:600; transition:all .15s ease;
}
[data-testid="stSidebar"] .stButton > button:hover { background:rgba(255,255,255,.07); border-color:rgba(255,255,255,.10); color:#fff; }
[data-testid="stSidebar"] .stButton > button[kind="primary"] {
  background:linear-gradient(135deg,#A0E0EF,#60C1E5) !important; color:#1B365D !important;
  border-color:transparent !important; font-weight:800; box-shadow:0 6px 16px rgba(96,193,229,.28);
}
[data-testid="stSidebar"] .stButton > button[kind="primary"] * { color:#1B365D !important; }
[data-testid="stSidebar"] label p { font-size:11.5px !important; color:#B7C8D4 !important; font-weight:600; }
[data-testid="stSidebar"] [data-baseweb="select"] > div {
  background:rgba(255,255,255,.07) !important; border:1px solid rgba(255,255,255,.14) !important; border-radius:10px !important;
}
[data-testid="stSidebar"] [data-baseweb="select"] * { color:#fff !important; }
[data-testid="stSidebar"] svg { fill:#B7C8D4; }

/* ---------- Typography ---------- */
h1,h2,h3,h4,h5,h6 { color:var(--navy) !important; letter-spacing:-.2px; }
p, label, span, li, [data-testid="stMarkdownContainer"] { color:#2B3F50; }
[data-testid="stMain"] .stCaption, [data-testid="stMain"] small { color:#6B7C8C !important; }

/* ---------- Page header (inner pages) ---------- */
.page-head {
  display:flex; align-items:center; gap:16px; padding:8px 18px; border-radius:16px; margin-bottom:0;
  background:#fff; border:1px solid #E3E9EF; box-shadow:0 4px 18px rgba(27,54,93,.05); position:relative; overflow:hidden;
}
.page-head::before { content:""; position:absolute; left:0; top:0; bottom:0; width:5px; background:linear-gradient(180deg,#60C1E5,#005A9C); }
.page-head img, .page-head .mono {
  width:44px; height:44px; border-radius:12px; object-fit:contain; flex-shrink:0; background:#F4F6F9; padding:4px;
}
.page-head .mono { display:flex; align-items:center; justify-content:center; font-weight:800; color:#1B365D; background:linear-gradient(135deg,#A0E0EF,#60C1E5); padding:0; }
.page-head .ttl { color:var(--navy); font-weight:800; font-size:19px; line-height:1.15; }
.page-head .sub { color:var(--muted); font-size:12px; margin-top:3px; }
.page-head .chip {
  margin-left:auto; font-size:11px; font-weight:700; color:#005A9C; background:#E3F5FB;
  padding:6px 12px; border-radius:999px; white-space:nowrap;
}

/* ---------- Filter bar (inside the dashboard) ---------- */
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] {
  background:#fff; border:1px solid #E3E9EF !important; border-radius:16px; padding:2px 6px 4px 6px;
  box-shadow:0 4px 16px rgba(27,54,93,.045);
}
[data-testid="stMain"] label p { font-size:10.5px !important; font-weight:800 !important; letter-spacing:.8px; color:#6B7C8C !important; text-transform:uppercase; }
[data-testid="stMain"] [data-baseweb="select"] > div, [data-testid="stMain"] [data-baseweb="input"] > div {
  min-height:36px; border-radius:10px !important; background:#F4F6F9 !important; border:1px solid #E3E9EF !important;
}
[data-testid="stMain"] [data-baseweb="select"] *, [data-testid="stMain"] input { font-size:12.5px !important; color:#1B365D !important; }
.filter-title { font-size:10.5px; font-weight:800; letter-spacing:1.6px; color:#005A9C; margin:2px 0 0 2px; }

/* ---------- KPI cards ---------- */
.kpi {
  background:#fff; border:1px solid #E3E9EF; border-radius:16px; padding:10px 14px 9px 14px; min-height:84px;
  box-shadow:0 4px 16px rgba(27,54,93,.045); position:relative; overflow:hidden;
  transition:transform .15s ease, box-shadow .15s ease;
}
.kpi:hover { transform:translateY(-2px); box-shadow:0 10px 24px rgba(27,54,93,.09); }
.kpi::after { content:""; position:absolute; left:0; right:0; top:0; height:3px; background:var(--accent,#005A9C); }
.kpi-top { display:flex; align-items:center; justify-content:space-between; }
.kpi-label { color:var(--muted); font-size:10px; font-weight:800; letter-spacing:1.1px; }
.kpi-icon {
  width:28px; height:28px; border-radius:9px; display:flex; align-items:center; justify-content:center;
  font-size:14px; background:color-mix(in srgb, var(--accent,#005A9C) 14%, white);
}
.kpi-value { color:var(--navy); font-size:24px; font-weight:800; margin-top:4px; letter-spacing:-.5px; line-height:1.1; }
.kpi-note { color:var(--muted); font-size:10.5px; margin-top:4px; }
.kpi.neg .kpi-value { color:#D2453F; }
.kpi.pos .kpi-value { color:#1E9E6A; }

/* ---------- Charts ---------- */
div[data-testid="stPlotlyChart"] {
  background:#fff !important; border:1px solid #E3E9EF; border-radius:16px; padding:8px 10px;
  box-shadow:0 4px 16px rgba(27,54,93,.045);
}
div[data-testid="stDataFrame"] { border:1px solid #E3E9EF; border-radius:14px; overflow:hidden; }
div[data-testid="stMetric"] { background:#fff; border:1px solid #E3E9EF; border-radius:14px; padding:10px; }

/* ---------- Main buttons (CTA) ---------- */
[data-testid="stMain"] .stButton > button {
  background:linear-gradient(135deg,#1B365D,#005A9C); color:#fff; border:0; border-radius:12px;
  font-weight:700; padding:.65rem 1.5rem; box-shadow:0 8px 20px rgba(27,54,93,.22); transition:all .15s ease;
}
[data-testid="stMain"] .stButton > button * { color:#fff !important; }
[data-testid="stMain"] .stButton > button:hover { transform:translateY(-2px); box-shadow:0 12px 26px rgba(27,54,93,.28); }
[data-testid="stMain"] .stButton > button[kind="primary"] {
  background:linear-gradient(135deg,#A0E0EF,#60C1E5); box-shadow:0 8px 22px rgba(96,193,229,.38);
}
[data-testid="stMain"] .stButton > button[kind="primary"] * { color:#1B365D !important; font-weight:800; }

/* ---------- Home / Intro ---------- */
.flagbar { height:5px; background:linear-gradient(90deg,#CE1126 0 33.3%,#FFFFFF 33.3% 66.6%,#111111 66.6% 100%); }
.home-hero {
  display:grid; grid-template-columns:1.05fr .95fr; border-radius:26px; overflow:hidden; color:#fff; position:relative;
  background:
    radial-gradient(circle at 12% 0%, rgba(96,193,229,.20), transparent 40%),
    linear-gradient(120deg,#1B365D 0%,#0F4778 58%,#005A9C 120%);
  box-shadow:0 22px 50px rgba(27,54,93,.25); min-height:300px;
}
.home-hero .flagbar { position:absolute; top:0; left:0; right:0; z-index:3; }
.home-hero .left { padding:28px 40px 24px 42px; display:flex; flex-direction:column; justify-content:center; gap:16px; z-index:2; }
.home-hero .brand { display:flex; align-items:center; gap:16px; }
.home-hero .logo, .home-hero .logo-fallback {
  width:76px; height:76px; border-radius:20px; background:rgba(255,255,255,.95); object-fit:contain; padding:7px; flex-shrink:0;
  box-shadow:0 10px 24px rgba(0,0,0,.25);
}
.home-hero .logo-fallback {
  display:flex; align-items:center; justify-content:center; font-weight:800; font-size:26px; letter-spacing:1px;
  color:#1B365D; background:linear-gradient(135deg,#A0E0EF,#60C1E5); padding:0;
}
.home-hero h1 { color:#fff !important; margin:0; font-size:46px; font-weight:800; letter-spacing:2px; line-height:1; }
.home-hero .tag { color:#A0E0EF; font-size:12px; letter-spacing:2.4px; font-weight:700; margin-top:8px; }
.home-hero .desc { color:#D3E4EC; font-size:15px; line-height:1.65; max-width:520px; margin:0; }
.home-hero .pills { display:flex; gap:10px; flex-wrap:wrap; }
.home-hero .pill {
  background:rgba(255,255,255,.10); border:1px solid rgba(255,255,255,.18); color:#fff; padding:7px 14px;
  border-radius:999px; font-size:12px; font-weight:600; backdrop-filter:blur(4px);
}
.home-hero .right { position:relative; min-height:300px; }
.home-hero .right img.visual { position:absolute; inset:0; width:100%; height:100%; object-fit:contain; padding:18px 18px 0 0; }
.home-hero .right img.photo { position:absolute; inset:0; width:100%; height:100%; object-fit:cover; }
.home-hero .right.has-photo::after { content:""; position:absolute; inset:0; background:linear-gradient(90deg,#0F4778 0%,rgba(14,68,85,0) 45%); }

.sec-label { font-size:11px; font-weight:800; letter-spacing:2px; color:var(--muted); margin:10px 0 2px 2px; text-transform:uppercase; }
.person {
  display:flex; align-items:center; gap:14px; background:#fff; border:1px solid #E3E9EF; border-radius:16px;
  padding:14px 16px; box-shadow:0 4px 16px rgba(27,54,93,.045); height:100%; transition:transform .15s ease, box-shadow .15s ease;
}
.person:hover { transform:translateY(-2px); box-shadow:0 10px 24px rgba(27,54,93,.09); }
.person img, .person .fallback {
  width:60px; height:60px; border-radius:50%; object-fit:cover; flex-shrink:0; border:3px solid #E3F5FB;
}
.person .fallback {
  display:flex; align-items:center; justify-content:center; font-weight:800; font-size:17px; color:#005A9C;
  background:linear-gradient(135deg,#E3F5FB,#C4E9F5);
}
.person .role { font-size:9.5px; color:#005A9C; font-weight:800; letter-spacing:1.4px; }
.person .name { font-size:14px; color:var(--navy); font-weight:700; margin-top:2px; line-height:1.3; }
.person.instructor { background:linear-gradient(120deg,#fff,#EEF9FD); border-color:#BFE3F0; }
.person.instructor img, .person.instructor .fallback { border-color:#A0E0EF; width:72px; height:72px; }
.person.instructor .fallback { color:#1B365D; background:linear-gradient(135deg,#D3EEF7,#A0E0EF); }
.person.instructor .role { color:#005A9C; }
.person.instructor .name { font-size:17px; }
.person.leader { background:linear-gradient(120deg,#fff,#EEF9FD); border-color:#A0E0EF; }
.person.leader img, .person.leader .fallback { border-color:#005A9C; width:68px; height:68px; }

@media (max-width: 1100px) {
  .home-hero { grid-template-columns:1fr; }
  .home-hero .right { min-height:240px; }
  .home-hero h1 { font-size:36px; }
}
@media (max-width: 900px) {
  section[data-testid="stSidebar"] { width:260px !important; min-width:260px !important; max-width:260px !important; }
  [data-testid="stMain"] { margin-right:260px !important; width:calc(100% - 260px) !important; }
  .kpi-value { font-size:20px !important; }
}
@media (min-width: 901px) {
  [data-testid="stSidebar"][aria-expanded="false"] { width:230px !important; min-width:230px !important; transform:none !important; margin-right:0 !important; }
}
"""

def apply_styles():
    st.markdown(f"<style>{CSS_VARS}{CSS_BODY}</style>", unsafe_allow_html=True)

# Compact dashboard controls and reserve most viewport space for charts.
CSS_BODY += """
/* Compact KPI cards */
.kpi { padding:7px 10px 6px 10px !important; min-height:68px !important; }
.kpi-value { font-size:20px !important; margin-top:2px !important; }
.kpi-label { font-size:9px !important; }
.kpi-note { font-size:9px !important; margin-top:2px !important; }
.kpi-icon { width:23px !important; height:23px !important; font-size:12px !important; }
/* Compact filter strip */
[data-testid="stMain"] [data-testid="stVerticalBlockBorderWrapper"] { padding:0 4px 2px 4px !important; }
[data-testid="stMain"] [data-baseweb="select"] > div,
[data-testid="stMain"] [data-baseweb="input"] > div { min-height:30px !important; }
[data-testid="stMain"] label p { font-size:9px !important; margin-bottom:1px !important; }
[data-testid="stMain"] [data-testid="stVerticalBlock"] { gap:.32rem !important; }
/* Charts expand to use the available analytical canvas */
div[data-testid="stPlotlyChart"] { padding:4px 6px !important; }
@media (max-width: 1100px) {
  .kpi-value { font-size:17px !important; }
  [data-testid="stMainBlockContainer"], .block-container { padding:.45rem .55rem !important; }
}
@media (max-width: 700px) {
  .kpi { min-height:62px !important; }
  .kpi-value { font-size:15px !important; }
}
"""

# -*- coding: utf-8 -*-
"""
EGY_TRADE | Egyptian Foreign Trade Intelligence
Single-file Streamlit dashboard
Study period: 2021–2025

RUN:
    pip install streamlit pandas numpy plotly
    streamlit run app.py

DATA:
    Place the nine Star Schema CSV files in ./data beside this file,
    or update STAR_SCHEMA_DIR to your CSV folder.
"""

from __future__ import annotations

from pathlib import Path
import warnings
import html
import base64

import numpy as np
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

warnings.filterwarnings("ignore", category=FutureWarning)

# =============================================================================
# 01. PAGE CONFIGURATION | إعدادات الصفحة
# =============================================================================
st.set_page_config(
    page_title="EGY_TRADE | Foreign Trade Intelligence",
    page_icon="🌍",
    layout="wide",
    initial_sidebar_state="expanded",
)

BASE_DIR = Path(__file__).resolve().parent
# غيّر المسار التالي عند اختلاف مكان ملفات CSV / Change this path if your CSV folder differs.
STAR_SCHEMA_DIR = Path(
    r"D:\courses\data analysis\Final Project\Egyptian-Trade-Export-Opportunities\Data\Star Schima"
)
DATA_DIR = STAR_SCHEMA_DIR if STAR_SCHEMA_DIR.exists() else BASE_DIR / "data"
ASSETS_DIR = BASE_DIR / "assets"

PROJECT_NAME = "EGY_TRADE"
PROJECT_SUBTITLE = "Egyptian Foreign Trade Intelligence"
STUDY_PERIOD = "January 2021 – December 2025"

# =============================================================================
# 02. DESIGN SYSTEM | نظام التصميم والألوان
# =============================================================================
THEME = {
    "navy": "#17365D",
    "ocean": "#00649A",
    "sky": "#48B9DF",
    "ice": "#DFF3FA",
    "page": "#F3F6FA",
    "ink": "#243B53",
    "muted": "#718096",
    "white": "#FFFFFF",
    "green": "#15966A",
    "red": "#D9534F",
    "amber": "#E6A23C",
    "border": "#E2E8F0",
}
FLOW_COLORS = {"Export": THEME["ocean"], "Import": THEME["sky"],
               "Exports": THEME["ocean"], "Imports": THEME["sky"]}

# أسماء ملفات الأبعاد والفاكت / Star Schema CSV file names.
TABLE_FILES = {
    "fact": "Fact_EgyTrade.csv",
    "date": "Dim_Date.csv",
    "rates": "Dim_Rates.csv",
    "flow": "Dim_Flow.csv",
    "countries": "Dim_Countries.csv",
    "region": "Dim_Region.csv",
    "items": "Dim_Items.csv",
    "category": "Dim_Category.csv",
    "units": "Dim_Units.csv",
}

# مرادفات الأعمدة لدعم اختلاف حالة الأحرف وأسماء التصدير / Column aliases.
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
# 03. GLOBAL CSS | تنسيقات الواجهة
# =============================================================================
st.markdown(f"""
<style>
:root {{
 --navy:{THEME['navy']}; --ocean:{THEME['ocean']}; --sky:{THEME['sky']};
 --page:{THEME['page']}; --ink:{THEME['ink']}; --muted:{THEME['muted']};
}}
html, body, [class*="css"] {{ font-family: Inter, "Segoe UI", Arial, sans-serif; }}
.stApp {{
 background:var(--page);
 height:100vh !important;
 max-height:100vh !important;
 overflow:hidden !important;
}}
/* FIXED VIEWPORT / Keep the dashboard within the visible screen */
html, body {{ height:100vh !important; overflow:hidden !important; }}
[data-testid="stAppViewContainer"], [data-testid="stMain"],
section[data-testid="stSidebar"] {{
 height:100vh !important;
 max-height:100vh !important;
 overflow:hidden !important;
}}
[data-testid="stHeader"] {{ background:transparent; }}
[data-testid="stMainBlockContainer"] {{ max-width:1800px; height:calc(100vh - 8px); overflow:hidden; padding:.28rem .75rem .2rem; }}
[data-testid="stVerticalBlock"] {{ gap:.18rem; }}
section[data-testid="stSidebar"] {{
 background:linear-gradient(180deg,#17365D 0%,#102B49 100%);
 border-right:1px solid rgba(255,255,255,.08);
}}
section[data-testid="stSidebar"] * {{ color:#F5FAFF; }}
section[data-testid="stSidebar"] [data-testid="stMarkdownContainer"] p {{ color:#C8D8E8; }}
section[data-testid="stSidebar"] .stButton>button {{
 border:1px solid rgba(255,255,255,.12); border-radius:11px;
 background:rgba(255,255,255,.055); color:#F5FAFF; font-weight:650;
 min-height:40px; text-align:left; justify-content:flex-start;
}}
section[data-testid="stSidebar"] .stButton>button[kind="primary"] {{
 background:linear-gradient(120deg,#A9E5F5,#52BBDD); color:#123653;
 border:0; font-weight:800;
}}
section[data-testid="stSidebar"] .stButton>button[kind="primary"] * {{ color:#123653; }}
section[data-testid="stSidebar"] [data-baseweb="select"]>div {{
 background:rgba(255,255,255,.08); border-color:rgba(255,255,255,.18);
}}
.brand-box {{ padding:8px 4px 14px; }}
.brand-name {{ font-size:23px; font-weight:850; letter-spacing:1px; color:#fff; }}
.brand-sub {{ font-size:9px; letter-spacing:1.7px; color:#9FC5D8; font-weight:750; }}
.section-kicker {{ color:#6D8294; font-size:10px; font-weight:850; letter-spacing:1.8px; margin:4px 0 3px; line-height:1.1; }}
.page-header {{
 background:linear-gradient(115deg,#17365D,#075E91); border-radius:18px;
 padding:6px 14px; min-height:68px; max-height:72px; color:#fff; box-shadow:0 5px 16px rgba(23,54,93,.10);
 display:flex; align-items:center; justify-content:space-between; gap:12px;
}}
.page-header h1 {{ color:#fff !important; font-size:19px; line-height:1.1; margin:0; font-weight:850; }}
.page-header p {{ color:#D4E8F2; margin:3px 0 0; font-size:11px; line-height:1.2; }}
.header-chip {{ color:#17365D; background:#BFEAF6; border-radius:30px; padding:5px 10px; font-size:11px; font-weight:800; white-space:nowrap; }}
.filter-shell {{ background:#fff; border:1px solid #E1E8EF; border-radius:12px; padding:5px 8px 3px; box-shadow:0 3px 14px rgba(23,54,93,.04); }}
/* COMPACT FILTERS / Small one-line filter controls */
[data-testid="stMainBlockContainer"] [data-testid="stWidgetLabel"] {{ margin-bottom:0 !important; }}
[data-testid="stMainBlockContainer"] [data-testid="stWidgetLabel"] p {{ font-size:9px !important; line-height:1.05 !important; font-weight:750 !important; margin:0 0 2px !important; }}
[data-testid="stMainBlockContainer"] [data-baseweb="select"] > div {{ min-height:30px !important; height:30px !important; border-radius:7px !important; }}
[data-testid="stMainBlockContainer"] [data-baseweb="select"] input {{ font-size:10px !important; }}
[data-testid="stMainBlockContainer"] [data-baseweb="tag"] {{ height:19px !important; margin:1px 2px !important; }}
[data-testid="stMainBlockContainer"] [data-baseweb="tag"] span {{ font-size:9px !important; }}
[data-testid="stMainBlockContainer"] [data-testid="stTextInput"] input {{ min-height:30px !important; height:30px !important; font-size:10px !important; }}
[data-testid="stMainBlockContainer"] .stButton > button {{ min-height:30px !important; height:30px !important; padding:0 7px !important; font-size:10px !important; white-space:nowrap !important; }}
.filter-heading {{ font-size:9px; font-weight:850; letter-spacing:1px; color:#718096; margin:0 0 3px 2px; }}

.kpi-card {{
 background:#fff; border:1px solid #E2E8F0; border-radius:13px; padding:6px 9px;
 min-height:64px; box-shadow:0 4px 14px rgba(23,54,93,.045);
 border-top:4px solid var(--accent,#00649A);
}}
.kpi-label {{ font-size:10px; font-weight:850; letter-spacing:1px; color:#718096; }}
.kpi-value {{ font-size:clamp(15px,1.4vw,21px); line-height:1.08; font-weight:850; color:#17365D; margin-top:2px; }}
.kpi-note {{ color:#718096; font-size:9px; margin-top:2px; }}
.chart-shell {{ background:#fff; border:1px solid #E2E8F0; border-radius:15px; padding:5px 7px 1px; box-shadow:0 4px 14px rgba(23,54,93,.04); }}
div[data-testid="stPlotlyChart"] {{ background:transparent; }}
div[data-testid="stDataFrame"] {{ border:1px solid #E2E8F0; border-radius:12px; }}
.small-note {{ color:#718096; font-size:11px; }}
hr {{ border-color:#E1E8EF; }}
@media (max-width: 1100px) {{
 .page-header h1 {{ font-size:20px; }}
 .kpi-value {{ font-size:19px; }}
}}
@media (max-width: 700px) {{
 [data-testid="stMainBlockContainer"] {{ padding:.6rem .55rem 1.5rem; }}
 .page-header {{ padding:13px; align-items:flex-start; flex-direction:column; }}
 .header-chip {{ white-space:normal; }}
 .kpi-card {{ min-height:88px; padding:9px; }}
 .kpi-value {{ font-size:18px; }}
}}

/* INTRO SCREEN / شاشة المقدمة */
.intro-row {{ padding:12px 0; }}
.intro-hero {{ position:relative; isolation:isolate; overflow:hidden; min-height:250px; display:flex; align-items:center; text-align:left; color:#fff; padding:24px 34px; border-radius:18px; background:linear-gradient(110deg,#17365D 0%,#075E91 62%,#087DA8 100%); box-shadow:0 8px 25px rgba(23,54,93,.12); }}
 .intro-ship-image {{ position:absolute; z-index:0; top:0; right:0; width:64%; height:100%; object-fit:cover; object-position:center; opacity:.92; -webkit-mask-image:linear-gradient(to right,transparent 0%,rgba(0,0,0,.18) 18%,#000 58%); mask-image:linear-gradient(to right,transparent 0%,rgba(0,0,0,.18) 18%,#000 58%); }}
.intro-hero::after {{ content:""; position:absolute; z-index:1; inset:0; pointer-events:none; background:linear-gradient(90deg,rgba(23,54,93,.98) 0%,rgba(7,94,145,.92) 48%,rgba(7,94,145,.10) 100%); }}
.intro-hero-content {{ width:66%; position:relative; z-index:2; }}
.intro-brand {{ display:flex; align-items:center; gap:12px; margin-bottom:13px; }}
.intro-logo {{ width:58px; height:58px; object-fit:contain; border-radius:12px; background:rgba(255,255,255,.96); padding:5px; }}
.intro-brand-name {{ color:#fff; font-size:17px; font-weight:900; letter-spacing:1.8px; }}
.intro-eyebrow {{ color:#BFEAF6; font-size:9px; font-weight:850; letter-spacing:2.2px; }}
.intro-title {{ color:#fff; font-size:clamp(32px,4vw,48px); font-weight:950; letter-spacing:3px; line-height:1.08; margin-top:4px; }}
.intro-subtitle {{ color:#D4E8F2; font-size:14px; font-weight:700; margin-top:5px; }}
.intro-description {{ color:#E2F2F8; font-size:11px; max-width:650px; margin:10px 0 12px; line-height:1.55; }}
.intro-period {{ display:inline-block; color:#17365D; background:#BFEAF6; border-radius:30px; padding:6px 13px; font-size:9px; font-weight:900; letter-spacing:1px; }}
.intro-section-label {{ color:#17365D; font-size:10px; font-weight:900; letter-spacing:1.2px; padding:12px 0 7px; margin:0; }}
.intro-instructor-card {{ display:flex; align-items:center; gap:12px; background:#fff; border:1px solid #E2E8F0; border-radius:13px; padding:8px 13px; box-shadow:0 3px 12px rgba(23,54,93,.04); min-height:60px; }}
.intro-avatar {{ width:42px; height:42px; flex:0 0 42px; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:12px; font-weight:900; color:#fff; background:linear-gradient(135deg,#17365D,#48B9DF); box-shadow:0 3px 9px rgba(23,54,93,.15); }}
.instructor-avatar {{ background:linear-gradient(135deg,#075E91,#48B9DF); }}
.intro-person-copy {{ min-width:0; flex:1; }}
.intro-role {{ color:#718096; font-size:8px; font-weight:900; letter-spacing:1px; margin-bottom:3px; }}
.intro-person-name {{ color:#17365D; font-size:14px; font-weight:850; line-height:1.25; overflow-wrap:anywhere; }}
.intro-member-card {{ box-sizing:border-box; min-height:78px; height:78px; width:100%; display:flex; align-items:center; gap:11px; padding:9px 12px; margin:0 0 14px 0; text-align:left; background:#fff; border:1px solid #E2E8F0; border-radius:12px; box-shadow:0 3px 12px rgba(23,54,93,.035); }}
.intro-member-photo {{ width:52px; height:52px; flex:0 0 52px; object-fit:cover; border-radius:50%; border:2px solid #DFF3FA; }}
.intro-member-card .intro-avatar {{ width:48px; height:48px; flex:0 0 48px; }}
.intro-member-name {{ color:#243B53; font-size:10px; font-weight:850; line-height:1.3; overflow-wrap:anywhere; }}
.intro-footer {{ text-align:center; color:#8293A5; font-size:8px; font-weight:800; letter-spacing:1.4px; padding:7px 0 1px; }}
@media (max-width:900px) {{ .intro-hero {{ min-height:220px; padding:20px; }} .intro-hero-content {{ width:78%; }} .intro-member-card {{ height:74px; min-height:74px; }} }}
@media (max-width:650px) {{ .intro-hero {{ padding:16px; min-height:230px; }} .intro-hero-content {{ width:100%; }} .intro-ship-image {{ width:100%; opacity:.25; }} .intro-member-card {{ min-height:70px; height:auto; padding:8px; }} .intro-member-name {{ font-size:9px; }} }}

</style>
""", unsafe_allow_html=True)

# =============================================================================
# 04. DATA LOADING & MODEL PREPARATION | تحميل البيانات وتجهيز الموديل
# =============================================================================
def normalize_columns(df: pd.DataFrame, table_name: str) -> pd.DataFrame:
    """Normalize known column aliases without dropping original fields."""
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


@st.cache_data(show_spinner="Loading Star Schema CSV files...")
def load_tables(data_dir: str) -> dict[str, pd.DataFrame]:
    """Load all Star Schema tables once; cache avoids repeated disk reads."""
    folder = Path(data_dir)
    if not folder.exists():
        raise FileNotFoundError(
            f"Data folder not found: {folder}\n"
            "Place the nine CSV files in the data folder beside app.py or update STAR_SCHEMA_DIR."
        )
    tables, missing = {}, []
    for key, filename in TABLE_FILES.items():
        file_path = folder / filename
        if not file_path.is_file():
            missing.append(filename)
            continue
        try:
            frame = pd.read_csv(file_path, low_memory=False, encoding="utf-8-sig")
        except UnicodeDecodeError:
            frame = pd.read_csv(file_path, low_memory=False, encoding="cp1252")
        tables[key] = normalize_columns(frame, key)
    if missing:
        raise FileNotFoundError("Missing CSV files: " + ", ".join(missing))
    return tables


def merge_model(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    """Join dimensions to Fact using keys; validate many-to-one joins."""
    fact = tables["fact"].copy()
    merge_specs = [
        ("date", "Date_ID", "Date_ID"),
        ("rates", "Rate_ID", "Rate_ID"),
        ("flow", "Flow_ID", "Flow_ID"),
        ("countries", "Country_ID", "Country_ID"),
        ("region", "Region_ID", "Region_ID"),
        ("items", "Item_ID", "Item_ID"),
        ("category", "Category_Id", "Category_Id"),
        ("units", "Unit_ID", "Unit_ID"),
    ]
    for table_name, fact_key, dim_key in merge_specs:
        dim = tables.get(table_name)
        if dim is None or fact_key not in fact.columns or dim_key not in dim.columns:
            continue
        # Prevent duplicate dimension keys from multiplying Fact rows.
        dim_use = dim.drop_duplicates(subset=[dim_key]).copy()
        keep = [col for col in dim_use.columns if col == dim_key or col not in fact.columns]
        fact = fact.merge(
            dim_use[keep], how="left", left_on=fact_key, right_on=dim_key,
            suffixes=("", f"_{table_name}"), validate="many_to_one"
        )

    # Friendly labels: map common legacy field names to dashboard names.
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

    # Date dimensions / حقول التاريخ المشتقة.
    if "Trade_Date" in fact.columns:
        fact["Trade_Date"] = pd.to_datetime(fact["Trade_Date"], errors="coerce")
    elif "Trade_Year" in fact.columns and "Trade_Month" in fact.columns:
        fact["Trade_Date"] = pd.to_datetime(
            dict(year=pd.to_numeric(fact["Trade_Year"], errors="coerce"),
                 month=pd.to_numeric(fact["Trade_Month"], errors="coerce"), day=1),
            errors="coerce"
        )
    if "Trade_Date" in fact.columns:
        fact["Trade_Year"] = fact["Trade_Date"].dt.year
        fact["Trade_Month"] = fact["Trade_Date"].dt.month
        fact["Year_Month"] = fact["Trade_Date"].dt.to_period("M").astype(str)

    # Numeric fields / تحويل المقاييس إلى أرقام قبل الحسابات.
    for col in ["qty", "netWgt", "primaryValue", "Unit_Price", "Kg_Price",
                "Exchange_Rate", "Inflation_Rate"]:
        if col in fact.columns:
            fact[col] = pd.to_numeric(fact[col], errors="coerce")

    # Calculate prices only when source columns are absent.
    if "Unit_Price" not in fact.columns and {"primaryValue", "qty"}.issubset(fact.columns):
        fact["Unit_Price"] = fact["primaryValue"] / fact["qty"].replace(0, np.nan)
    if "Kg_Price" not in fact.columns and {"primaryValue", "netWgt"}.issubset(fact.columns):
        fact["Kg_Price"] = fact["primaryValue"] / fact["netWgt"].replace(0, np.nan)
    return fact


@st.cache_data(show_spinner=False)
def prepare_data(data_dir: str):
    tables = load_tables(data_dir)
    return tables, merge_model(tables)


# =============================================================================
# 05. SHARED HELPERS | دوال مساعدة مشتركة
# =============================================================================
def compact(value) -> str:
    """Format large values with K / M / B suffixes."""
    try:
        x = float(value)
    except (TypeError, ValueError):
        return "—"
    if not np.isfinite(x):
        return "—"
    sign = "-" if x < 0 else ""
    x = abs(x)
    if x >= 1e9:
        return f"{sign}{x/1e9:,.2f}B"
    if x >= 1e6:
        return f"{sign}{x/1e6:,.2f}M"
    if x >= 1e3:
        return f"{sign}{x/1e3:,.2f}K"
    return f"{sign}{x:,.2f}"


def safe_sum(df: pd.DataFrame, col: str) -> float:
    return float(pd.to_numeric(df[col], errors="coerce").fillna(0).sum()) if col in df else 0.0


def empty_figure(title: str, message: str = "No data available for the selected filters.") -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=message, x=.5, y=.5, xref="paper", yref="paper",
                       showarrow=False, font=dict(color=THEME["muted"], size=12))
    fig.update_layout(title=title, height=300, template="plotly_white",
                      margin=dict(l=20, r=20, t=48, b=25))
    return style_figure(fig)


def style_figure(fig: go.Figure) -> go.Figure:
    """Apply one consistent chart style to every figure."""
    fig.update_layout(
        template="plotly_white",
        colorway=[THEME["ocean"], THEME["sky"], THEME["green"], THEME["amber"], THEME["navy"]],
        font=dict(family="Inter, Segoe UI, Arial", color=THEME["ink"], size=11),
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=28, r=18, t=48, b=32),
        legend=dict(orientation="h", yanchor="bottom", y=1.02, x=0,
                    font=dict(size=10), bgcolor="rgba(0,0,0,0)"),
        title=dict(font=dict(size=13, color=THEME["navy"]), x=.02, xanchor="left"),
        hoverlabel=dict(bgcolor=THEME["navy"], font=dict(color="white")),
    )
    fig.update_xaxes(showgrid=True, gridcolor="#EDF1F5", zerolinecolor="#D5DEE8",
                     tickfont=dict(size=9, color=THEME["muted"]))
    fig.update_yaxes(showgrid=True, gridcolor="#EDF1F5", zerolinecolor="#D5DEE8",
                     tickfont=dict(size=9, color=THEME["muted"]))
    return fig


def show_chart(fig: go.Figure, key: str, height: int):
    """Render responsive Plotly chart; height is calculated per row."""
    fig.update_layout(height=height)
    st.plotly_chart(fig, use_container_width=True, theme="streamlit",
                    config={"displayModeBar": False, "responsive": True}, key=key)


def chart_card(title: str, fig: go.Figure, key: str, height: int):
    """A chart card with consistent container spacing."""
    with st.container(border=True):
        show_chart(fig, key, height)


def page_header(title: str, subtitle: str, count: int | None = None):
    """Standard page header /    ."""
    count_html = f'<span class="header-chip">{count:,} records</span>' if count is not None else ""
    st.markdown(
        f'<div class="page-header"><div><h1>{html.escape(title)}</h1>'
        f'<p>{html.escape(subtitle)}</p></div>{count_html}</div>',
        unsafe_allow_html=True,
    )


def metric_card(label: str, value: str, note: str, accent: str):
    st.markdown(
        f'<div class="kpi-card" style="--accent:{accent}">'
        f'<div class="kpi-label">{html.escape(label)}</div>'
        f'<div class="kpi-value">{html.escape(value)}</div>'
        f'<div class="kpi-note">{html.escape(note)}</div></div>',
        unsafe_allow_html=True,
    )


def top_n_value() -> int:
    return int(st.session_state.get("top_n", 10))


def top_dimension(df: pd.DataFrame, dimension: str, measure: str = "primaryValue", n: int | None = None):
    if dimension not in df or measure not in df:
        return pd.DataFrame(columns=[dimension, measure])
    grouped = (df.groupby(dimension, dropna=True, as_index=False)[measure]
                 .sum().sort_values(measure, ascending=False))
    return grouped.head(n or top_n_value())


def flow_data(df: pd.DataFrame, flow: str) -> pd.DataFrame:
    if "flowDesc" not in df:
        return df.iloc[0:0]
    return df[df["flowDesc"].astype(str).str.strip().str.lower().eq(flow.lower())]


def trade_kpis(df: pd.DataFrame):
    """Five headline KPIs /   ."""
    flow = df["flowDesc"].astype(str).str.strip().str.lower() if "flowDesc" in df else pd.Series("", index=df.index)
    exports = safe_sum(df.loc[flow.eq("export")], "primaryValue")
    imports = safe_sum(df.loc[flow.eq("import")], "primaryValue")
    balance = exports - imports
    coverage = exports / imports * 100 if imports else 0
    total_trade = exports + imports
    return [
        ("TOTAL TRADE", compact(total_trade), "Imports + Exports", THEME["navy"]),
        ("TOTAL IMPORTS", compact(imports), "Egyptian purchases from world", THEME["sky"]),
        ("TOTAL EXPORTS", compact(exports), "Egyptian sales to world", THEME["ocean"]),
        ("TRADE BALANCE", compact(balance), "Exports − Imports", THEME["green"] if balance >= 0 else THEME["red"]),
        ("EXPORT COVERAGE", f"{coverage:,.1f}%", "Exports / Imports", THEME["amber"]),
    ]


def chart_export_import(df: pd.DataFrame) -> go.Figure:
    if not {"flowDesc", "primaryValue"}.issubset(df.columns):
        return empty_figure("Exports vs Imports")
    g = df.groupby("flowDesc", as_index=False)["primaryValue"].sum()
    fig = px.bar(g, x="flowDesc", y="primaryValue", color="flowDesc",
                 color_discrete_map=FLOW_COLORS, text_auto=".3s",
                 labels={"flowDesc": "Trade Flow", "primaryValue": "Trade Value"})
    return style_figure(fig)


def chart_balance(df: pd.DataFrame) -> go.Figure:
    if "flowDesc" not in df or "primaryValue" not in df:
        return empty_figure("Trade Balance")
    totals = df.groupby("flowDesc")["primaryValue"].sum()
    exp, imp = float(totals.get("Export", 0)), float(totals.get("Import", 0))
    vals = [exp, imp, exp - imp]
    fig = go.Figure(go.Bar(
        x=["Exports", "Imports", "Trade Balance"], y=vals,
        marker_color=[THEME["green"], THEME["sky"], THEME["red"] if exp < imp else THEME["green"]],
        text=[compact(v) for v in vals], textposition="outside",
    ))
    fig.update_layout(yaxis_title="Trade Value", showlegend=False)
    return style_figure(fig)


def chart_coverage(df: pd.DataFrame) -> go.Figure:
    if "flowDesc" not in df or "primaryValue" not in df:
        return empty_figure("Export Coverage")
    totals = df.groupby("flowDesc")["primaryValue"].sum()
    imp, exp = float(totals.get("Import", 0)), float(totals.get("Export", 0))
    coverage = exp / imp * 100 if imp else 0
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=coverage,
        number={"suffix": "%", "valueformat": ".1f"},
        title={"text": "Exports as a share of Imports"},
        gauge={"axis": {"range": [0, max(100, coverage * 1.15)]},
               "bar": {"color": THEME["ocean"]},
               "steps": [{"range": [0, 33], "color": "#FCE8E7"},
                         {"range": [33, 66], "color": "#FFF3D8"},
                         {"range": [66, max(100, coverage * 1.15)], "color": "#DFF3FA"}]},
    ))
    return style_figure(fig)


def chart_monthly_trend(df: pd.DataFrame) -> go.Figure:
    if not {"Year_Month", "flowDesc", "primaryValue"}.issubset(df.columns):
        return empty_figure("Monthly Trade Trend", "Date or trade flow columns are unavailable.")
    g = df.groupby(["Year_Month", "flowDesc"], as_index=False)["primaryValue"].sum()
    g = g.sort_values("Year_Month")
    fig = px.line(g, x="Year_Month", y="primaryValue", color="flowDesc",
                  color_discrete_map=FLOW_COLORS, markers=False,
                  labels={"Year_Month": "Month", "primaryValue": "Trade Value"})
    fig.update_xaxes(tickangle=-35, nticks=12)
    return style_figure(fig)


def chart_annual_trade(df: pd.DataFrame) -> go.Figure:
    if not {"Trade_Year", "flowDesc", "primaryValue"}.issubset(df.columns):
        return empty_figure("Annual Trade Value", "Year field is unavailable.")
    g = df.groupby(["Trade_Year", "flowDesc"], as_index=False)["primaryValue"].sum()
    fig = px.bar(g, x="Trade_Year", y="primaryValue", color="flowDesc",
                 barmode="group", color_discrete_map=FLOW_COLORS,
                 labels={"Trade_Year": "Year", "primaryValue": "Trade Value"})
    return style_figure(fig)


def chart_top_products(df: pd.DataFrame, flow: str | None = None) -> go.Figure:
    data = flow_data(df, flow) if flow else df
    dimension = "cmdDesc" if "cmdDesc" in data else "cmdCode"
    g = top_dimension(data, dimension)
    if g.empty:
        return empty_figure("Top Products")
    fig = px.bar(g.sort_values("primaryValue"), x="primaryValue", y=dimension,
                 orientation="h", color_discrete_sequence=[THEME["ocean"]])
    fig.update_layout(yaxis_title="", xaxis_title="Trade Value")
    return style_figure(fig)


def chart_top_countries(df: pd.DataFrame, flow: str | None = None) -> go.Figure:
    data = flow_data(df, flow) if flow else df
    g = top_dimension(data, "partnerDesc")
    if g.empty:
        return empty_figure("Top Trading Partners")
    fig = px.bar(g.sort_values("primaryValue"), x="primaryValue", y="partnerDesc",
                 orientation="h", color_discrete_sequence=[THEME["sky"]])
    fig.update_layout(yaxis_title="", xaxis_title="Trade Value")
    return style_figure(fig)


def chart_category_share(df: pd.DataFrame, flow: str | None = None) -> go.Figure:
    data = flow_data(df, flow) if flow else df
    if "Category_Name" not in data:
        return empty_figure("Product Category Share", "Category_Name is missing.")
    g = top_dimension(data, "Category_Name", n=top_n_value())
    if g.empty:
        return empty_figure("Product Category Share")
    fig = px.pie(g, names="Category_Name", values="primaryValue", hole=.58)
    return style_figure(fig)


def chart_regions(df: pd.DataFrame) -> go.Figure:
    if not {"Region", "primaryValue"}.issubset(df.columns):
        return empty_figure("Regional Trade")
    g = top_dimension(df, "Region", n=15)
    fig = px.bar(g.sort_values("primaryValue"), x="primaryValue", y="Region",
                 orientation="h", color_discrete_sequence=[THEME["ocean"]])
    return style_figure(fig)


def chart_prices(df: pd.DataFrame) -> go.Figure:
    price_col = "Kg_Price" if "Kg_Price" in df else "Unit_Price"
    if not {price_col, "Year_Month", "flowDesc"}.issubset(df.columns):
        return empty_figure("Price Trend", "Price or date columns are unavailable.")
    g = df.groupby(["Year_Month", "flowDesc"], as_index=False)[price_col].median()
    fig = px.line(g, x="Year_Month", y=price_col, color="flowDesc",
                  color_discrete_map=FLOW_COLORS, markers=True)
    fig.update_xaxes(tickangle=-35, nticks=12)
    return style_figure(fig)


def chart_quantity_weight(df: pd.DataFrame) -> go.Figure:
    if not {"flowDesc", "qty", "netWgt"}.issubset(df.columns):
        return empty_figure("Quantity & Net Weight")
    g = df.groupby("flowDesc", as_index=False)[["qty", "netWgt"]].sum()
    long = g.melt(id_vars="flowDesc", var_name="Measure", value_name="Total")
    fig = px.bar(long, x="flowDesc", y="Total", color="Measure", barmode="group")
    return style_figure(fig)


# =============================================================================
# 06. FILTER ROW | الصف الأول: الفلاتر
# =============================================================================
FILTER_KEYS = ["flt_year", "flt_month", "flt_flow", "flt_region", "flt_country", "flt_category", "flt_search", "flt_topn"]


def reset_filters():
    """Reset filters using Streamlit session state /   ."""
    for key in FILTER_KEYS:
        st.session_state.pop(key, None)


def render_filter_row(model: pd.DataFrame) -> pd.DataFrame:
    """Render compact one-line global filters without consuming dashboard rows."""
    filtered = model.copy()
    with st.container(border=True):
        st.markdown('<div class="filter-heading">GLOBAL FILTERS</div>', unsafe_allow_html=True)
        cols = st.columns([.78, .82, .95, 1.0, 1.18, 1.08, 1.15, .58, .72], gap="small")

        years = sorted(pd.to_numeric(model.get("Trade_Year", pd.Series(dtype=float)), errors="coerce").dropna().astype(int).unique().tolist())
        if years:
            selected_years = cols[0].multiselect("Year", years, default=[], key="flt_year", placeholder="All years")
            if selected_years:
                filtered = filtered[filtered["Trade_Year"].isin(selected_years)]

        months = list(range(1, 13))
        if "Trade_Month" in filtered.columns:
            selected_months = cols[1].multiselect("Month", months, default=[], key="flt_month", placeholder="All months", format_func=lambda x: pd.Timestamp(2000, int(x), 1).strftime("%b"))
            if selected_months:
                filtered = filtered[filtered["Trade_Month"].isin(selected_months)]

        filter_specs = [
            (2, "flowDesc", "Trade Flow", "flt_flow"),
            (3, "Region", "Region", "flt_region"),
            (4, "partnerDesc", "Country", "flt_country"),
            (5, "Category_Name", "Category", "flt_category"),
        ]
        for idx, field, label, key in filter_specs:
            if field in filtered.columns:
                options = sorted(filtered[field].dropna().astype(str).unique().tolist())
                chosen = cols[idx].multiselect(label, options, default=[], key=key, placeholder="All")
                if chosen:
                    filtered = filtered[filtered[field].astype(str).isin(chosen)]

        search = cols[6].text_input("Search", key="flt_search", placeholder="HS / Country")
        if search.strip():
            mask = pd.Series(False, index=filtered.index)
            for field in ["cmdCode", "cmdDesc", "partnerDesc"]:
                if field in filtered.columns:
                    mask |= filtered[field].astype(str).str.contains(search.strip(), case=False, na=False, regex=False)
            filtered = filtered[mask]

        top_n = cols[7].selectbox("Top N", [5, 10, 15, 20], index=1, key="flt_topn")
        st.session_state["top_n"] = top_n
        cols[8].button("↺ Reset", on_click=reset_filters, key="reset_all_filters", use_container_width=True)
    return filtered


# =============================================================================
# 07. SCREEN LAYOUTS | الشاشات مفصولة وكل شاشة لها تصميمها
# =============================================================================
def render_overview(df: pd.DataFrame):
    """
    Executive Overview follows the exact five-row specification:
    Row 1 filters (rendered before this function)
    Row 2 page title
    Row 3 KPI cards
    Row 4 three charts
    Row 5 two charts
    """
    # ROW 2 — Dashboard title / الصف الثاني: عنوان الشاشة.
    page_header("Executive Overview", "Egypt's foreign trade performance | 2021–2025", len(df))

    # ROW 3 — KPI cards / الصف الثالث: المؤشرات الرئيسية.
    st.markdown('<div class="section-kicker">ROW 3 · KEY PERFORMANCE INDICATORS</div>', unsafe_allow_html=True)
    kpis = trade_kpis(df)
    kpi_cols = st.columns(5, gap="small")
    for col, item in zip(kpi_cols, kpis):
        with col:
            metric_card(*item)

    # ROW 4 — Three charts / الصف الرابع: ثلاثة رسوم بيانية.
    st.markdown('<div class="section-kicker">ROW 4 · TRADE PERFORMANCE</div>', unsafe_allow_html=True)
    row4 = st.columns(3, gap="small")
    row4_charts = [
        ("overview_import_export", chart_export_import(df), "Exports vs Imports"),
        ("overview_balance", chart_balance(df), "Trade Balance"),
        ("overview_coverage", chart_coverage(df), "Export Coverage"),
    ]
    # Dynamic sizing: 3 charts share the row, so use a shorter chart height.
    row4_height = 245 if len(row4_charts) == 3 else 260
    for col, (key, fig, title) in zip(row4, row4_charts):
        with col:
            with st.container(border=True):
                show_chart(fig, key, row4_height)

    # ROW 5 — Two charts / الصف الخامس: رسمان بعرض أكبر.
    st.markdown('<div class="section-kicker">ROW 5 · TIME SERIES & ANNUAL COMPARISON</div>', unsafe_allow_html=True)
    row5 = st.columns(2, gap="small")
    row5_charts = [
        ("overview_monthly", chart_monthly_trend(df)),
        ("overview_annual", chart_annual_trade(df)),
    ]
    # Two charts have more horizontal room; increase height for readable labels.
    row5_height = 265 if len(row5_charts) == 2 else 280
    for col, (key, fig) in zip(row5, row5_charts):
        with col:
            with st.container(border=True):
                show_chart(fig, key, row5_height)


def render_import_dashboard(df: pd.DataFrame):
    page_header("Import Dashboard", "Egyptian imports: products, supplier markets and structure", len(df))
    imp = flow_data(df, "Import")
    values = [
        ("IMPORT VALUE", compact(safe_sum(imp, "primaryValue")), "Total imports", THEME["sky"]),
        ("NET WEIGHT", compact(safe_sum(imp, "netWgt")), "Total net weight", THEME["ocean"]),
        ("QUANTITY", compact(safe_sum(imp, "qty")), "Reported quantity", THEME["navy"]),
        ("PRODUCTS", compact(imp["Item_ID"].nunique() if "Item_ID" in imp else imp.get("cmdCode", pd.Series()).nunique()), "Unique products", THEME["green"]),
    ]
    for col, item in zip(st.columns(4, gap="small"), values):
        with col:
            metric_card(*item)

    # First visual row: product ranking | centered map | supplier ranking.
    row = st.columns(3, gap="small")
    product_fig = chart_top_products(imp)
    product_fig.update_layout(title="Top imported products")
    country_fig = chart_top_countries(imp)
    country_fig.update_layout(title="Top supplier countries")
    with row[0]:
        with st.container(border=True):
            show_chart(product_fig, "imp_products", 275)
    with row[1]:
        if {"partnerISO", "partnerDesc", "primaryValue"}.issubset(imp.columns):
            render_map(imp, "Import partners by value", "imp_map", height=275)
        else:
            with st.container(border=True):
                show_chart(empty_figure("Import partners map", "Valid partner ISO3 codes are unavailable."), "imp_map_missing", 275)
    with row[2]:
        with st.container(border=True):
            show_chart(country_fig, "imp_countries", 275)

    # Move category composition below the three-column visual row.
    category_fig = chart_category_share(imp)
    category_fig.update_layout(title="Import value by product category", showlegend=True,
                               legend=dict(orientation="h", y=-.12, x=.5, xanchor="center"))
    lower = st.columns([1, 2, 1], gap="small")
    with lower[1]:
        with st.container(border=True):
            show_chart(category_fig, "imp_categories", 190)

def render_export_dashboard(df: pd.DataFrame):
    page_header("Export Dashboard", "Egyptian exports: products, destination markets and diversification", len(df))
    exp = flow_data(df, "Export")
    values = [
        ("EXPORT VALUE", compact(safe_sum(exp, "primaryValue")), "Total exports", THEME["ocean"]),
        ("NET WEIGHT", compact(safe_sum(exp, "netWgt")), "Total net weight", THEME["sky"]),
        ("QUANTITY", compact(safe_sum(exp, "qty")), "Reported quantity", THEME["navy"]),
        ("DESTINATIONS", compact(exp["Country_ID"].nunique() if "Country_ID" in exp else exp.get("partnerDesc", pd.Series()).nunique()), "Partner markets", THEME["green"]),
    ]
    for col, item in zip(st.columns(4, gap="small"), values):
        with col:
            metric_card(*item)

    # First visual row: product ranking | centered map | destination ranking.
    row = st.columns(3, gap="small")
    product_fig = chart_top_products(exp)
    product_fig.update_layout(title="Top exported products")
    country_fig = chart_top_countries(exp)
    country_fig.update_layout(title="Top destination countries")
    with row[0]:
        with st.container(border=True):
            show_chart(product_fig, "exp_products", 275)
    with row[1]:
        if {"partnerISO", "partnerDesc", "primaryValue"}.issubset(exp.columns):
            render_map(exp, "Export destinations by value", "exp_map", height=275)
        else:
            with st.container(border=True):
                show_chart(empty_figure("Export destinations map", "Valid partner ISO3 codes are unavailable."), "exp_map_missing", 275)
    with row[2]:
        with st.container(border=True):
            show_chart(country_fig, "exp_countries", 275)

    # Move category composition below the three-column visual row.
    category_fig = chart_category_share(exp)
    category_fig.update_layout(title="Export value by product category", showlegend=True,
                               legend=dict(orientation="h", y=-.12, x=.5, xanchor="center"))
    lower = st.columns([1, 2, 1], gap="small")
    with lower[1]:
        with st.container(border=True):
            show_chart(category_fig, "exp_categories", 190)

def render_map(df: pd.DataFrame, title: str, key: str, height: int = 285):
    """Country choropleth based on ISO3; gracefully skips invalid or missing ISO codes."""
    required = {"partnerISO", "partnerDesc", "primaryValue"}
    if not required.issubset(df.columns):
        st.info("Map not available: partnerISO is missing from Dim_Countries.")
        return
    data = df.groupby(["partnerISO", "partnerDesc"], as_index=False)["primaryValue"].sum()
    data["partnerISO"] = data["partnerISO"].astype(str).str.upper().str.strip()
    data = data[data["partnerISO"].str.fullmatch(r"[A-Z]{3}", na=False)]
    if data.empty:
        st.info("Map not available: no valid ISO3 country codes.")
        return
    fig = px.choropleth(data, locations="partnerISO", color="primaryValue",
                        hover_name="partnerDesc", projection="natural earth",
                        color_continuous_scale=["#DFF3FA", "#48B9DF", "#17365D"])
    fig.update_layout(title=title, height=height, margin=dict(l=0, r=0, t=42, b=0),
                      geo=dict(showframe=False, showcoastlines=True, showland=True,
                               landcolor="#EDF2F7", showcountries=True, countrycolor="white",
                               fitbounds="locations"))
    with st.container(border=True):
        show_chart(style_figure(fig), key, height)


def render_product_analysis(df: pd.DataFrame):
    page_header("Product Intelligence", "HS product mix, product-level trade balance and concentration", len(df))
    st.markdown('<div class="section-kicker">PRODUCT PERFORMANCE</div>', unsafe_allow_html=True)
    row = st.columns(2)
    figs = [chart_top_products(df), chart_category_share(df)]
    for col, fig, key in zip(row, figs, ["product_top", "product_share"]):
        with col:
            with st.container(border=True): show_chart(fig, key, 275)
    if {"cmdDesc", "flowDesc", "primaryValue"}.issubset(df.columns):
        p = df.pivot_table(index="cmdDesc", columns="flowDesc", values="primaryValue", aggfunc="sum", fill_value=0)
        p["Trade Balance"] = p.get("Export", 0) - p.get("Import", 0)
        p = p.reindex(p["Trade Balance"].abs().sort_values(ascending=False).head(15).index)
        p = p.reset_index()
        st.markdown("#### Product-level trade balance |    ")
        st.dataframe(p, use_container_width=True, hide_index=True)


def render_country_analysis(df: pd.DataFrame):
    page_header("Countries & Regions", "Partner market exposure, regional structure and country trade balance", len(df))
    row = st.columns(2)
    for col, fig, key in zip(row, [chart_regions(df), chart_top_countries(df)],
                             ["country_regions", "country_partners"]):
        with col:
            with st.container(border=True): show_chart(fig, key, 275)
    if {"partnerDesc", "flowDesc", "primaryValue"}.issubset(df.columns):
        p = df.pivot_table(index="partnerDesc", columns="flowDesc", values="primaryValue", aggfunc="sum", fill_value=0)
        p["Trade Balance"] = p.get("Export", 0) - p.get("Import", 0)
        p = p.reindex(p["Trade Balance"].abs().sort_values(ascending=False).head(20).index).reset_index()
        st.markdown("#### Country trade balance |    ")
        st.dataframe(p, use_container_width=True, hide_index=True)


def render_economic_analysis(df: pd.DataFrame):
    page_header("Economic & Price Intelligence", "Exchange rates, inflation and trade unit-value trends", len(df))
    row = st.columns(2)
    for col, fig, key in zip(row, [chart_prices(df), chart_quantity_weight(df)],
                             ["economic_prices", "economic_qty_weight"]):
        with col:
            with st.container(border=True): show_chart(fig, key, 275)

    # Scatter plot: association only, not a causal relationship.
    if {"Exchange_Rate", "Kg_Price"}.issubset(df.columns):
        sample = df[["Exchange_Rate", "Kg_Price", "flowDesc"]].replace([np.inf, -np.inf], np.nan).dropna()
        if len(sample) > 5000:
            sample = sample.sample(5000, random_state=42)
        if not sample.empty:
            fig = px.scatter(sample, x="Exchange_Rate", y="Kg_Price", color="flowDesc",
                             color_discrete_map=FLOW_COLORS, opacity=.55,
                             labels={"Exchange_Rate": "Exchange Rate", "Kg_Price": "Price per Kg"})
            with st.container(border=True): show_chart(style_figure(fig), "economic_fx_scatter", 260)
    else:
        st.info("Exchange-rate scatter requires Exchange_Rate and Kg_Price fields.")


def render_data_validation(tables: dict[str, pd.DataFrame]):
    page_header("Data Model Validation", "Source table inventory, primary keys and foreign-key coverage")
    summary = pd.DataFrame([
        {"Table": name, "Rows": len(frame), "Columns": len(frame.columns),
         "Memory (MB)": round(frame.memory_usage(deep=True).sum() / 1024**2, 2)}
        for name, frame in tables.items()
    ])
    st.markdown("#### Loaded tables |  ")
    st.dataframe(summary, use_container_width=True, hide_index=True)

    # Validate dimension primary keys / فحص المفاتيح الأساسية.
    pk_rows = []
    for name, key in PRIMARY_KEYS.items():
        frame = tables.get(name, pd.DataFrame())
        exists = key in frame.columns
        nulls = int(frame[key].isna().sum()) if exists else None
        duplicates = int(frame[key].duplicated().sum()) if exists else None
        pk_rows.append({"Dimension": name, "Primary Key": key, "Nulls": nulls,
                        "Duplicates": duplicates,
                        "Status": "PASS" if exists and nulls == 0 and duplicates == 0 else "CHECK"})
    st.markdown("#### Dimension primary keys |  ")
    st.dataframe(pd.DataFrame(pk_rows), use_container_width=True, hide_index=True)

    # Validate Fact foreign keys / فحص المفاتيح الأجنبية.
    fact = tables["fact"]
    fk_rows = []
    for fact_key, (dim_name, dim_key) in FOREIGN_KEYS.items():
        dim = tables.get(dim_name, pd.DataFrame())
        if fact_key not in fact.columns or dim_key not in dim.columns:
            fk_rows.append({"Fact Key": fact_key, "Dimension": dim_name,
                            "Unmatched": "Missing column", "Status": "CHECK"})
            continue
        values = set(dim[dim_key].dropna().astype(str))
        non_null = fact[fact_key].dropna().astype(str)
        unmatched = int((~non_null.isin(values)).sum())
        fk_rows.append({"Fact Key": fact_key, "Dimension": dim_name,
                        "Fact Nulls": int(fact[fact_key].isna().sum()),
                        "Unmatched": unmatched,
                        "Status": "PASS" if unmatched == 0 else "CHECK"})
    st.markdown("#### Fact foreign keys |  ")
    st.dataframe(pd.DataFrame(fk_rows), use_container_width=True, hide_index=True)



# =============================================================================
# 07. INTRO SCREEN | شاشة المقدمة والفريق
# =============================================================================
def _asset_data_uri(path: Path) -> str | None:
    'Read a local asset as a browser-ready data URI.'
    if not path.exists() or not path.is_file():
        return None
    mime = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg", ".webp": "image/webp"}.get(path.suffix.lower(), "application/octet-stream")
    try:
        return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")
    except OSError:
        return None


def _first_existing_asset(candidates: list[Path]) -> Path | None:
    return next((candidate for candidate in candidates if candidate.exists() and candidate.is_file()), None)


def render_intro():
    'Render project introduction and compact team cards.'
    instructor = {"name": "Dr. Amal Mahmoud", "role": "PROJECT INSTRUCTOR", "initials": "AM"}
    team = [
        {"name": "Kirelus Yousef Fathi Bishara", "role": "TEAM LEADER", "initials": "KY", "photo": "kirelus"},
        {"name": "Beniamin Masoud Felemon Poktor", "role": "TEAM MEMBER", "initials": "BM", "photo": "beniamin"},
        {"name": "Salwa AbdElFattah AbdElMonaem Ali", "role": "TEAM MEMBER", "initials": "SA", "photo": "salwa"},
        {"name": "Marian Ragaee Maher Fahem", "role": "TEAM MEMBER", "initials": "MR", "photo": "marian"},
        {"name": "Marwa Mohamed abd el aleem abozeid", "role": "TEAM MEMBER", "initials": "MM", "photo": "marwa"},
        {"name": "Nahla Hefny Mahmoud Ismail", "role": "TEAM MEMBER", "initials": "NH", "photo": "nahla"},
    ]

    # Resolve project assets from ./assets and ./assets/team.
    logo_path = _first_existing_asset([ASSETS_DIR / name for name in ("logo.png", "logo.webp", "logo.jpg", "Logo.png")])
    ship_path = _first_existing_asset([ASSETS_DIR / name for name in ("hero.jpg", "hero.png", "ship.jpg", "ship.png", "container_ship.jpg", "container_ship.png", "trade_background.jpg")])
    logo_uri = _asset_data_uri(logo_path) if logo_path else None
    ship_uri = _asset_data_uri(ship_path) if ship_path else None
    logo_html = f'<img class="intro-logo" src="{logo_uri}" alt="EGY_TRADE logo">' if logo_uri else '<div class="intro-logo intro-avatar">ET</div>'
    ship_image_html = f'<img class="intro-ship-image" src="{ship_uri}" alt="Container ship">' if ship_uri else ''

    # ROW 1 — Brand, project title and maritime visual / الصف الأول: الهوية والعنوان والصورة البحرية.
    hero_html = f'''<div class="intro-row intro-hero">{ship_image_html}<div class="intro-hero-content">
            <div class="intro-brand">{logo_html}<div class="intro-brand-name">EGY_TRADE</div></div>
            <div class="intro-eyebrow">EGYPTIAN FOREIGN TRADE INTELLIGENCE</div>
            <div class="intro-title">EGY_TRADE</div>
            <div class="intro-subtitle">Egyptian Foreign Trade Intelligence</div>
            <div class="intro-description">An interactive analytical platform for understanding Egypt's imports, exports, trade balance, product performance and international trading partners.</div>
            <div class="intro-period">ANALYSIS PERIOD&nbsp; | &nbsp;2021 – 2025</div>
        </div></div>'''
    st.markdown(hero_html.lstrip(), unsafe_allow_html=True)

    # ROW 2 — Project instructor / الصف الثاني: المحاضر.
    instructor_html = f'''<div class="intro-row"><div class="intro-section-label">PROJECT INSTRUCTOR</div>
        <div class="intro-instructor-card"><div class="intro-avatar instructor-avatar">{instructor['initials']}</div>
        <div class="intro-person-copy"><div class="intro-role">{instructor['role']}</div><div class="intro-person-name">{html.escape(instructor['name'])}</div></div></div></div>'''
    st.markdown(instructor_html, unsafe_allow_html=True)

    # ROW 3 — Compact horizontal team cards / الصف الثالث: بطاقات الفريق الأفقية المدمجة.
    st.markdown('<div class="intro-section-label">PROJECT TEAM</div>', unsafe_allow_html=True)
    # Render two explicit rows to prevent Streamlit columns from stacking cards too tightly.
    for row_start in range(0, len(team), 3):
        member_cols = st.columns(3, gap="medium")
        for col, person in zip(member_cols, team[row_start:row_start + 3]):
            with col:
                photo_path = _first_existing_asset([ASSETS_DIR / "team" / f"{person['photo']}.{ext}" for ext in ("jpg", "jpeg", "png", "webp")])
                photo_uri = _asset_data_uri(photo_path) if photo_path else None
                avatar_html = f'<img class="intro-member-photo" src="{photo_uri}" alt="">' if photo_uri else f'<div class="intro-avatar">{person["initials"]}</div>'
                card_html = f'''<div class="intro-member-card">{avatar_html}<div class="intro-person-copy">
                    <div class="intro-member-name">{html.escape(person['name'])}</div><div class="intro-role">{person['role']}</div>
                    </div></div>'''
                st.markdown(card_html, unsafe_allow_html=True)
        if row_start + 3 < len(team):
            st.markdown('<div style="height:14px"></div>', unsafe_allow_html=True)

    st.markdown('<div class="intro-footer">EGY_TRADE · FOREIGN TRADE ANALYSIS · 2021–2025</div>', unsafe_allow_html=True)


# =============================================================================
# 08. NAVIGATION & APP CONTROL | التنقل والتحكم في التطبيق
# =============================================================================
PAGES = {
    "Intro": "🌍  Intro",
    "Executive Overview": "📊  Executive Overview",
    "Import Dashboard": "📥  Import Dashboard",
    "Export Dashboard": "📤  Export Dashboard",
    "Product Intelligence": "📦  Product Intelligence",
    "Countries & Regions": "🌍  Countries & Regions",
    "Economic & Price Intelligence": "💹  Economic & Price",
    "Data Model Validation": "✅  Data Validation",
}

if "active_page" not in st.session_state or st.session_state.active_page not in PAGES:
    st.session_state.active_page = "Intro"

# Load once and show a useful diagnostic if files are missing.
try:
    TABLES, MODEL = prepare_data(str(DATA_DIR))
    DATA_READY, LOAD_ERROR = True, None
except Exception as error:
    TABLES, MODEL = None, None
    DATA_READY, LOAD_ERROR = False, str(error)

with st.sidebar:
    st.markdown(
        '<div class="brand-box"><div class="brand-name">🌍 EGY_TRADE</div>'
        '<div class="brand-sub">FOREIGN TRADE INTELLIGENCE</div></div>',
        unsafe_allow_html=True,
    )
    st.markdown("---")
    st.markdown("### NAVIGATION")
    for page_name, label in PAGES.items():
        st.button(
            label, key=f"nav_{page_name}", use_container_width=True,
            type="primary" if st.session_state.active_page == page_name else "secondary",
            on_click=lambda p=page_name: st.session_state.update(active_page=p),
        )
    st.markdown("---")
    st.caption(f"Study period \n{STUDY_PERIOD}")
    st.caption("Ocean Blue UI | Single-file Streamlit app")

ACTIVE_PAGE = st.session_state.active_page

if ACTIVE_PAGE == "Intro":
    # Intro screen / شاشة المقدمة والتعريف بفريق المشروع.
    render_intro()

elif not DATA_READY:
    page_header("Data not loaded", "Please check the Star Schema CSV files and folder path.")
    st.error(LOAD_ERROR or "Unknown loading error")

else:
    # ROW 1 — Global filter controls / الصف الأول: الفلاتر.
    FILTERED = render_filter_row(MODEL)

    # Dedicated screen routing / كل شاشة لها دالة مستقلة وتصميم مستقل.
    if ACTIVE_PAGE == "Executive Overview":
        render_overview(FILTERED)
    elif ACTIVE_PAGE == "Import Dashboard":
        render_import_dashboard(FILTERED)
    elif ACTIVE_PAGE == "Export Dashboard":
        render_export_dashboard(FILTERED)
    elif ACTIVE_PAGE == "Product Intelligence":
        render_product_analysis(FILTERED)
    elif ACTIVE_PAGE == "Countries & Regions":
        render_country_analysis(FILTERED)
    elif ACTIVE_PAGE == "Economic & Price Intelligence":
        render_economic_analysis(FILTERED)
    elif ACTIVE_PAGE == "Data Model Validation":
        render_data_validation(TABLES)


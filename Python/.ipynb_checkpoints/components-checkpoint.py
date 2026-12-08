from pathlib import Path
import base64
import html
import pandas as pd
import streamlit as st

from config import (ASSETS_DIR, TEAM_DIR, PROJECT_NAME, PROJECT_SUBTITLE, STUDY_PERIOD,
                    THEME, INSTRUCTOR, TEAM_LEADER, TEAM_MEMBERS, FILTER_KEYS)
from charts import compact, flow_subset

def load_image_uri(path: Path) -> str | None:
    if not path.exists():
        return None
    mime = {
        ".png": "image/png",
        ".jpg": "image/jpeg",
        ".jpeg": "image/jpeg",
        ".webp": "image/webp",
    }.get(path.suffix.lower())
    if not mime:
        return None
    try:
        raw = base64.b64encode(path.read_bytes()).decode("ascii")
        return f"data:{mime};base64,{raw}"
    except OSError:
        return None

def metric_card(label: str, value: str, note: str = "", icon: str = "",
                accent: str = "#005A9C", tone: str = ""):
    st.markdown(
        f'<div class="kpi {tone}" style="--accent:{accent}">'
        f'<div class="kpi-top"><div class="kpi-label">{html.escape(label)}</div>'
        f'<div class="kpi-icon">{icon}</div></div>'
        f'<div class="kpi-value">{html.escape(value)}</div>'
        f'<div class="kpi-note">{html.escape(note)}</div></div>',
        unsafe_allow_html=True,
    )

def render_hero(title: str = "", caption: str = ""):
    """Compact header used on the analysis pages."""
    logo_uri = load_image_uri(ASSETS_DIR / "logo.png")
    logo = (f'<img src="{logo_uri}" alt="logo">' if logo_uri
            else '<div class="mono">ET</div>')
    st.markdown(
        f'<div class="page-head">{logo}<div><div class="ttl">{html.escape(title or PROJECT_NAME)}</div>'
        f'<div class="sub">{html.escape(caption or PROJECT_SUBTITLE)}</div></div>'
        f'<div class="chip">{html.escape(STUDY_PERIOD)}</div></div>',
        unsafe_allow_html=True,
    )

def select_values(df: pd.DataFrame, column: str, label: str):
    if column not in df.columns:
        return []
    vals = df[column].dropna().astype(str).unique().tolist()
    return sorted(vals)

def apply_filters(df: pd.DataFrame) -> pd.DataFrame:
    st.sidebar.markdown("## GLOBAL FILTERS")
    st.sidebar.caption("All dashboard pages respond to these filters.")

    if st.sidebar.button("Reset all filters", use_container_width=True):
        for key in ["flt_year", "flt_month", "flt_flow", "flt_country",
                    "flt_region", "flt_category", "flt_hs"]:
            st.session_state.pop(key, None)
        st.rerun()

    filtered = df.copy()

    if "Trade_Year" in filtered.columns:
        years = sorted(pd.to_numeric(filtered["Trade_Year"], errors="coerce").dropna().astype(int).unique())
        chosen = st.sidebar.multiselect("Year", years, default=years, key="flt_year")
        if chosen:
            filtered = filtered[filtered["Trade_Year"].isin(chosen)]

    if "Trade_Month" in filtered.columns:
        months = sorted(pd.to_numeric(filtered["Trade_Month"], errors="coerce").dropna().astype(int).unique())
        chosen = st.sidebar.multiselect("Month", months, default=months, key="flt_month")
        if chosen:
            filtered = filtered[filtered["Trade_Month"].isin(chosen)]

    for column, label, key in [
        ("flowDesc", "Trade Flow", "flt_flow"),
        ("partnerDesc", "Country", "flt_country"),
        ("Region", "Region", "flt_region"),
        ("Category_Name", "Product Category", "flt_category"),
        ("cmdCode", "HS Code", "flt_hs"),
    ]:
        if column in filtered.columns:
            values = select_values(filtered, column, label)
            if values:
                chosen = st.sidebar.multiselect(
                    label, values, default=values, key=key
                )
                if chosen:
                    filtered = filtered[filtered[column].astype(str).isin(chosen)]

    return filtered

def render_trade_kpis(df: pd.DataFrame):
    flow = df["flowDesc"].astype(str).str.strip().str.lower()
    exports = df.loc[flow.eq("export"), "primaryValue"].sum()
    imports = df.loc[flow.eq("import"), "primaryValue"].sum()
    balance = exports - imports
    coverage = exports / imports * 100 if imports else 0
    values = [
        ("TOTAL TRADE", compact(exports + imports), "Imports + Exports", "🌐", THEME["navy"], ""),
        ("IMPORTS", compact(imports), "Total import value", "📥", THEME["sky"], ""),
        ("EXPORTS", compact(exports), "Total export value", "📤", THEME["ocean"], ""),
        ("TRADE BALANCE", compact(balance), "Exports − Imports", "⚖️",
         THEME["positive"] if balance >= 0 else THEME["negative"], "pos" if balance >= 0 else "neg"),
        ("EXPORT COVERAGE", f"{coverage:,.1f}%", "Exports / Imports", "🎯", THEME["blue"], ""),
    ]
    cols = st.columns(5)
    for col, (label, value, note, icon, accent, tone) in zip(cols, values):
        with col:
            metric_card(label, value, note, icon, accent, tone)

def _ship_svg() -> str:
    """Built-in container-ship illustration, used when no hero photo is supplied."""
    palette = ["#CE1126", "#60C1E5", "#005A9C", "#F2F5F7", "#60C1E5", "#CE1126", "#005A9C", "#60C1E5"]
    boxes = []
    rows = [(187, 8, 118), (159, 6, 142), (131, 4, 166)]
    for r, (y, n, x0) in enumerate(rows):
        for i in range(n):
            c = palette[(i * 3 + r * 2) % len(palette)]
            x = x0 + i * 33
            boxes.append(f'<rect x="{x}" y="{y}" width="31" height="26" rx="2" fill="{c}"/>'
                         f'<rect x="{x}" y="{y}" width="31" height="5" rx="2" fill="#000" opacity=".12"/>')
    return (
        '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 560 340">'
        '<defs><linearGradient id="w" x1="0" y1="0" x2="0" y2="1">'
        '<stop offset="0" stop-color="#60C1E5" stop-opacity=".55"/><stop offset="1" stop-color="#1B365D" stop-opacity=".9"/>'
        '</linearGradient>'
        '<radialGradient id="g"><stop offset="0" stop-color="#A0E0EF" stop-opacity=".55"/><stop offset="1" stop-color="#A0E0EF" stop-opacity="0"/></radialGradient></defs>'
        '<circle cx="430" cy="92" r="120" fill="url(#g)"/><circle cx="430" cy="92" r="44" fill="#A0E0EF"/>'
        '<g stroke="#fff" stroke-opacity=".16" stroke-width="2" fill="none">'
        '<path d="M40 230 V120 H110 M40 120 L70 98 H150 M100 120 V230"/></g>'
        + "".join(boxes) +
        '<rect x="408" y="146" width="62" height="74" rx="4" fill="#F2F5F7"/>'
        '<rect x="414" y="154" width="50" height="10" rx="2" fill="#1B365D"/>'
        '<rect x="420" y="124" width="14" height="26" fill="#CE1126"/><rect x="420" y="124" width="14" height="6" fill="#111"/>'
        '<rect x="414" y="172" width="8" height="8" rx="1" fill="#1B365D" opacity=".7"/>'
        '<rect x="428" y="172" width="8" height="8" rx="1" fill="#1B365D" opacity=".7"/>'
        '<rect x="442" y="172" width="8" height="8" rx="1" fill="#1B365D" opacity=".7"/>'
        '<path d="M70 216 H486 L452 268 H108 Z" fill="#071B29"/>'
        '<path d="M76 224 H482 L479 229 H79 Z" fill="#CE1126"/>'
        '<path d="M0 262 Q70 244 140 262 T280 262 T420 262 T560 262 V340 H0 Z" fill="url(#w)"/>'
        '<path d="M0 286 Q70 270 140 286 T280 286 T420 286 T560 286 V340 H0 Z" fill="#005A9C" opacity=".45"/>'
        '<path d="M0 308 Q70 294 140 308 T280 308 T420 308 T560 308 V340 H0 Z" fill="#1B365D" opacity=".55"/>'
        '</svg>'
    )

def _svg_uri(svg: str) -> str:
    return "data:image/svg+xml;base64," + base64.b64encode(svg.encode("utf-8")).decode("ascii")

def _person_html(person: dict, css: str = "") -> str:
    uri = load_image_uri(TEAM_DIR / person["photo"])
    avatar = (f'<img src="{uri}" alt="">' if uri
              else f'<div class="fallback">{html.escape(person["initials"])}</div>')
    return (f'<div class="person {css}">{avatar}<div>'
            f'<div class="role">{html.escape(person["role"])}</div>'
            f'<div class="name">{html.escape(person["name"])}</div></div></div>')

def show_introduction():
    logo_uri = load_image_uri(ASSETS_DIR / "logo.png")
    logo = (f'<img class="logo" src="{logo_uri}" alt="logo">' if logo_uri
            else '<div class="logo-fallback">ET</div>')

    photo_uri = None
    for fname in ("hero.jpg", "hero.png", "ship.jpg", "ship.png", "trade_background.jpg"):
        photo_uri = load_image_uri(ASSETS_DIR / fname)
        if photo_uri:
            break
    if photo_uri:
        right = f'<div class="right has-photo"><img class="photo" src="{photo_uri}" alt=""></div>'
    else:
        right = f'<div class="right"><img class="visual" src="{_svg_uri(_ship_svg())}" alt=""></div>'

    hero_html = (
        '<div class="home-hero"><div class="flagbar"></div>'
        f'<div class="left"><div class="brand">{logo}<div><h1>{html.escape(PROJECT_NAME)}</h1>'
        f'<div class="tag">{html.escape(PROJECT_SUBTITLE.upper())}</div></div></div>'
        '<p class="desc">An interactive analytical platform for Egypt\'s imports and exports: trade balance, '
        'product intelligence, partner countries and regional performance.</p>'
        f'<div class="pills"><span class="pill">📅 {html.escape(STUDY_PERIOD)}</span>'
        '<span class="pill">📥 Imports</span><span class="pill">📤 Exports</span>'
        '<span class="pill">🌍 Partners &amp; Regions</span></div></div>'
        f'{right}</div>'
    )
    st.markdown(hero_html, unsafe_allow_html=True)

    st.markdown('<div class="sec-label">Project Instructor</div>', unsafe_allow_html=True)
    st.markdown(_person_html(INSTRUCTOR, "instructor"), unsafe_allow_html=True)

    st.markdown('<div class="sec-label">Project Team</div>', unsafe_allow_html=True)
    team = [(TEAM_LEADER, "leader")] + [(m, "") for m in TEAM_MEMBERS]
    for start in range(0, len(team), 3):
        cols = st.columns(3, gap="large")
        for col, (person, css) in zip(cols, team[start:start + 3]):
            with col:
                st.markdown(_person_html(person, css), unsafe_allow_html=True)
        st.markdown('<div style="height:10px"></div>', unsafe_allow_html=True)

    st.write("")
    st.button("Go to Overview  →", key="cta_overview", type="primary",
              on_click=lambda: st.session_state.update(active_page="Executive Overview"))

def reset_filters():
    for key in FILTER_KEYS:
        st.session_state[key] = "" if key == "filter_search" else "All"

def render_filter_bar(model: pd.DataFrame) -> pd.DataFrame:
    """Filters live inside the dashboard, in one tidy row. Returns the filtered data."""
    filtered = model
    with st.container(border=True):
        widths = [1.10, .60, .62, .88, 1.10, 1.00, .55, .65]
        c = st.columns(widths, gap="small")

        # 1) search a country by typing letters
        search = c[0].text_input("🔎 Search country", key="filter_search",
                                 placeholder="type letters, e.g. ger")
        if search.strip() and "partnerDesc" in filtered.columns:
            filtered = filtered[filtered["partnerDesc"].astype(str)
                                .str.contains(search.strip(), case=False, regex=False, na=False)]

        def pick(col_idx, field, label, key, frame):
            if field not in frame.columns:
                return frame
            options = sorted(frame[field].dropna().astype(str).unique().tolist())
            if st.session_state.get(key, "All") not in ["All"] + options:
                st.session_state[key] = "All"
            chosen = c[col_idx].selectbox(label, ["All"] + options, key=key)
            return frame if chosen == "All" else frame[frame[field].astype(str).eq(chosen)]

        filtered = pick(1, "Trade_Year", "Year", "filter_year", filtered)
        filtered = pick(2, "flowDesc", "Flow", "filter_flow", filtered)
        filtered = pick(3, "Region", "Region", "filter_region", filtered)
        filtered = pick(4, "partnerDesc", "Country", "filter_country", filtered)
        filtered = pick(5, "Category_Name", "Category", "filter_category", filtered)

        st.session_state.top_n = c[6].selectbox("Top N", [5, 10, 15, 20], index=1, key="top_n_selector")
        c[7].markdown("<div style='height:27px'></div>", unsafe_allow_html=True)
        c[7].button("Reset", key="reset_filters", on_click=reset_filters, use_container_width=True)
    return filtered
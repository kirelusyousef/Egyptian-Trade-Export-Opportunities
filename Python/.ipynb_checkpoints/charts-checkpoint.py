import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from config import THEME, FLOW_COLORS

def compact(value) -> str:
    if pd.isna(value):
        return "N/A"
    value = float(value)
    av = abs(value)
    if av >= 1e9:
        return f"{value / 1e9:,.2f}B"
    if av >= 1e6:
        return f"{value / 1e6:,.2f}M"
    if av >= 1e3:
        return f"{value / 1e3:,.2f}k"
    return f"{value:,.2f}"

def _short(text, n: int = 44) -> str:
    """Shorten long labels but keep the distinguishing end of the text."""
    text = str(text)
    return text if len(text) <= n else text[:26] + "…" + text[-16:]

def _short_unique(labels) -> list:
    """Short labels; identical ones get an invisible suffix so bars never merge."""
    seen, out = {}, []
    for lab in labels:
        sh = _short(lab)
        k = seen.get(sh, 0)
        seen[sh] = k + 1
        out.append(sh + "\u200b" * k)
    return out

def apply_kmb(fig):
    """Every number on the chart is shown as k (thousand), M (million), B (billion)."""
    horizontal = False
    for t in fig.data:
        try:
            if t.type == "bar":
                horiz = t.orientation == "h"
                vals, cats = (t.x, t.y) if horiz else (t.y, t.x)
                if vals is None or cats is None:
                    continue
                nums = [float(v) for v in vals]
                fm = [compact(v) for v in nums]
                full = [str(c) for c in cats]
                if horiz:
                    horizontal = True
                    t.y = _short_unique(full)
                t.customdata = [[a, b] for a, b in zip(full, fm)]
                label = f"{t.name}: " if t.name else ""
                t.hovertemplate = f"<b>%{{customdata[0]}}</b><br>{label}%{{customdata[1]}}<extra></extra>"
            elif t.type == "scatter" and t.y is not None and t.x is not None:
                fm = [compact(float(v)) for v in t.y]
                t.customdata = [[b] for b in fm]
                label = f"{t.name}: " if t.name else ""
                t.hovertemplate = f"%{{x}}<br>{label}%{{customdata[0]}}<extra></extra>"
            elif t.type == "pie" and t.values is not None:
                fm = [compact(float(v)) for v in t.values]
                t.customdata = [[b] for b in fm]
                t.hovertemplate = "<b>%{label}</b><br>%{customdata[0]} (%{percent})<extra></extra>"
        except Exception:
            continue
    if horizontal:
        fig.update_xaxes(exponentformat="B", showexponent="all")
    else:
        fig.update_yaxes(exponentformat="B", showexponent="all")
    try:
        fig.update_coloraxes(colorbar_exponentformat="B", colorbar_showexponent="all")
    except Exception:
        pass
    return fig

def money_axis(fig, columns=None):
    fig.update_layout(
        template="plotly_white",
        colorway=[THEME["ocean"], THEME["sky"], THEME["blue"], THEME["navy"],
                  "#7A8FB5", "#E0564F", "#4F7CAC", "#C5D0DD"],
        font=dict(family="Inter, Arial, sans-serif", color="#2B3F50", size=11),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=42, r=24, t=48, b=38),
        legend=dict(
            orientation="h", yanchor="bottom", y=1.02, x=0,
            font=dict(color="#2B3F50", size=10),
            bgcolor="rgba(255,255,255,0)",
        ),
        hoverlabel=dict(bgcolor="#1B365D", font=dict(color="#FFFFFF", size=11),
                        bordercolor="#1B365D"),
        title=dict(font=dict(color="#1B365D", size=14, family="Inter, Arial, sans-serif"),
                   x=0.02, xanchor="left"),
    )
    fig.update_xaxes(
        gridcolor="#EDF1F5", linecolor="#D5DDE5", showline=True,
        tickfont=dict(color="#5B6E7E", size=9),
        title_font=dict(color="#5B6E7E", size=10),
        zerolinecolor="#C9D3DC",
    )
    fig.update_yaxes(
        gridcolor="#EDF1F5", linecolor="#D5DDE5",
        tickfont=dict(color="#5B6E7E", size=9),
        title_font=dict(color="#5B6E7E", size=10),
        zerolinecolor="#C9D3DC",
    )
    apply_kmb(fig)
    # Keep Import / Export colours identical on every chart.
    def _recolor(trace):
        color = FLOW_COLORS.get(str(getattr(trace, "name", "")))
        if not color:
            return
        try:
            if trace.type in ("bar", "histogram"):
                trace.update(marker=dict(color=color))
            elif trace.type == "scatter":
                trace.update(line=dict(color=color), marker=dict(color=color))
        except Exception:
            pass
    try:
        fig.for_each_trace(_recolor)
    except Exception:
        pass
    return fig

def empty_chart(title: str, reason: str = "No data available for the selected filters.") -> go.Figure:
    fig = go.Figure()
    fig.add_annotation(text=reason, x=.5, y=.5, xref="paper", yref="paper",
                       showarrow=False, font=dict(color=THEME["muted"], size=12))
    fig.update_layout(title=title, template="plotly_white", height=300,
                      margin=dict(l=10, r=10, t=45, b=10))
    return fig

def chart_or_empty(df, required, title, builder, height: int = 330):
    if df.empty or any(c not in df.columns for c in required):
        return empty_chart(title)
    try:
        fig = builder()
        fig.update_layout(title=title, height=height)
        return money_axis(fig)
    except Exception as exc:
        return empty_chart(title, f"Chart unavailable: {exc}")

def aggregate_flow(df: pd.DataFrame, group_cols: list[str]) -> pd.DataFrame:
    return df.groupby(group_cols + ["flowDesc"], dropna=False, as_index=False)["primaryValue"].sum()

def top_dimension(df: pd.DataFrame, dimension: str, measure: str, n: int | None = None):
    if dimension not in df.columns or measure not in df.columns:
        return pd.DataFrame()

    top_n = int(st.session_state.get("top_n", 10)) if n is None else n
    rank_measure = st.session_state.get("top_rank_metric", measure)
    if rank_measure not in df.columns:
        rank_measure = measure

    grouped = df.groupby(dimension, dropna=False).agg(
        Display_Value=(measure, "sum"),
        Rank_Value=(rank_measure, "sum"),
    ).reset_index()

    grouped = grouped.sort_values("Rank_Value", ascending=False).head(top_n)
    return grouped[[dimension, "Display_Value"]].rename(
        columns={"Display_Value": measure}
    )

def build_chart_61(df):
    g = aggregate_flow(df, [])
    return px.bar(g, x="flowDesc", y="primaryValue", color="flowDesc",
                  color_discrete_sequence=[THEME["ocean"], THEME["sky"]],
                  labels={"flowDesc": "Trade Flow", "primaryValue": "Trade Value"})

def build_chart_62(df):
    if not {"flowDesc", "primaryValue"}.issubset(df.columns):
        return empty_chart("6.2 Trade Balance")
    piv = df.pivot_table(index="flowDesc", values="primaryValue", aggfunc="sum")
    imports = piv["primaryValue"].get("Import", 0)
    exports = piv["primaryValue"].get("Export", 0)
    fig = go.Figure(go.Bar(
        x=["Exports", "Imports", "Trade Balance"],
        y=[exports, imports, exports - imports],
        marker_color=[THEME["positive"], THEME["warning"], THEME["negative"]],
        text=[compact(exports), compact(imports), compact(exports-imports)],
        textposition="outside",
    ))
    return fig

def build_chart_63(df):
    if "flowDesc" not in df.columns:
        return empty_chart("6.3 Export Coverage")
    totals = df.groupby("flowDesc")["primaryValue"].sum()
    imp, exp = totals.get("Import", 0), totals.get("Export", 0)
    coverage = exp / imp * 100 if imp else 0
    fig = go.Figure(go.Indicator(
        mode="gauge+number", value=coverage,
        number={"suffix": "%", "valueformat": ".1f"},
        title={"text": "Exports / Imports"},
        gauge={"axis": {"range": [0, 100]},
               "bar": {"color": THEME["ocean"]},
               "steps": [{"range": [0, 50], "color": "#EEF2F6"},
                         {"range": [50, 100], "color": "#E3F5FB"}]},
    ))
    return fig

def build_chart_64(df):
    d = df[df["flowDesc"].astype(str).str.lower().eq("import")]
    g = top_dimension(d, "cmdDesc", "primaryValue")
    return px.bar(g.sort_values("primaryValue"), x="primaryValue", y="cmdDesc",
                  orientation="h", labels={"cmdDesc": "Product", "primaryValue": "Imports"},
                  color_discrete_sequence=[THEME["ocean"]])

def build_chart_65(df):
    d = df[df["flowDesc"].astype(str).str.lower().eq("import")]
    g = top_dimension(d, "partnerDesc", "primaryValue")
    return px.bar(g.sort_values("primaryValue"), x="primaryValue", y="partnerDesc",
                  orientation="h", labels={"partnerDesc": "Country", "primaryValue": "Imports"},
                  color_discrete_sequence=[THEME["blue"]])

def build_chart_66(df):
    d = df[df["flowDesc"].astype(str).str.lower().eq("import")]
    g = top_dimension(d, "Category_Name", "primaryValue")
    return px.pie(g, names="Category_Name", values="primaryValue", hole=.58)

def build_chart_67(df):
    d = df[df["flowDesc"].astype(str).str.lower().eq("export")]
    g = top_dimension(d, "cmdDesc", "primaryValue")
    return px.bar(g.sort_values("primaryValue"), x="primaryValue", y="cmdDesc",
                  orientation="h", color_discrete_sequence=[THEME["positive"]])

def build_chart_68(df):
    d = df[df["flowDesc"].astype(str).str.lower().eq("export")]
    g = top_dimension(d, "partnerDesc", "primaryValue")
    return px.bar(g.sort_values("primaryValue"), x="primaryValue", y="partnerDesc",
                  orientation="h", color_discrete_sequence=[THEME["sky"]])

def build_chart_69(df):
    d = df[df["flowDesc"].astype(str).str.lower().eq("export")]
    g = top_dimension(d, "Category_Name", "primaryValue")
    return px.pie(g, names="Category_Name", values="primaryValue", hole=.58)

def build_chart_610(df):
    if not {"cmdDesc", "flowDesc", "primaryValue"}.issubset(df.columns):
        return empty_chart("6.10 Product-Level Trade Balance")
    p = df.pivot_table(index="cmdDesc", columns="flowDesc",
                       values="primaryValue", aggfunc="sum", fill_value=0)
    p["Trade Balance"] = p.get("Export", 0) - p.get("Import", 0)
    g = p.reindex(p["Trade Balance"].abs().sort_values(ascending=False).head(10).index)
    g = g.reset_index()
    return px.bar(g, x="Trade Balance", y="cmdDesc", orientation="h",
                  color="Trade Balance", color_continuous_scale="RdBu")

def build_chart_611(df):
    g = df.pivot_table(index="cmdDesc", columns="flowDesc",
                       values="primaryValue", aggfunc="sum", fill_value=0)
    g["Total"] = g.sum(axis=1)
    g = g.sort_values("Total", ascending=False).head(10).drop(columns="Total").reset_index()
    return px.bar(g, x="cmdDesc", y=[c for c in ["Import", "Export"] if c in g.columns],
                  barmode="group")

def build_chart_612(df):
    g = top_dimension(df, "partnerDesc", "primaryValue", 12)
    return px.bar(g.sort_values("primaryValue"), x="primaryValue", y="partnerDesc",
                  orientation="h", color_discrete_sequence=[THEME["ocean"]])

def build_chart_613(df):
    g = top_dimension(df, "Region", "primaryValue", 15)
    return px.bar(g.sort_values("primaryValue"), x="primaryValue", y="Region",
                  orientation="h", color_discrete_sequence=[THEME["blue"]])

def build_chart_614(df):
    p = df.pivot_table(index="partnerDesc", columns="flowDesc",
                       values="primaryValue", aggfunc="sum", fill_value=0)
    p["Trade Balance"] = p.get("Export", 0) - p.get("Import", 0)
    g = p.reindex(p["Trade Balance"].abs().sort_values(ascending=False).head(12).index)
    g = g.reset_index()
    return px.bar(g, x="Trade Balance", y="partnerDesc", orientation="h",
                  color="Trade Balance", color_continuous_scale="RdBu")

def build_chart_615(df):
    g = df.groupby(["Trade_Year", "flowDesc"], as_index=False)["primaryValue"].sum()
    return px.bar(g, x="Trade_Year", y="primaryValue", color="flowDesc", barmode="group")

def build_chart_616(df):
    g = df.groupby("flowDesc", as_index=False)[["qty", "netWgt"]].sum()
    melt = g.melt(id_vars="flowDesc", var_name="Measure", value_name="Total")
    return px.bar(melt, x="flowDesc", y="Total", color="Measure", barmode="group")

def build_chart_617(df):
    price_col = "Kg_Price" if "Kg_Price" in df.columns else "Unit_Price"
    g = df.groupby(["Year_Month", "flowDesc"], as_index=False)[price_col].median()
    return px.line(g, x="Year_Month", y=price_col, color="flowDesc", markers=True)

def build_chart_618(df):
    g = df.groupby(["Year_Month", "flowDesc"], as_index=False)["primaryValue"].sum()
    return px.line(g, x="Year_Month", y="primaryValue", color="flowDesc", markers=False)

def build_chart_619(df):
    g = df.groupby(["Trade_Month", "flowDesc"], as_index=False)["primaryValue"].mean()
    g["Month_Name"] = g["Trade_Month"].map({
        1:"Jan",2:"Feb",3:"Mar",4:"Apr",5:"May",6:"Jun",
        7:"Jul",8:"Aug",9:"Sep",10:"Oct",11:"Nov",12:"Dec"
    })
    return px.line(g, x="Month_Name", y="primaryValue", color="flowDesc", markers=True)

def build_chart_620(df):
    g = df.groupby(["Year_Month", "flowDesc"], as_index=False)["primaryValue"].sum()
    g = g.sort_values(["flowDesc", "Year_Month"]).copy()
    g["Rolling_3M_Volatility"] = (
        g.groupby("flowDesc")["primaryValue"]
        .transform(lambda series: series.rolling(3, min_periods=2).std())
    )
    return px.line(g, x="Year_Month", y="Rolling_3M_Volatility",
                   color="flowDesc", markers=False)

def show_chart_grid(df: pd.DataFrame, names: list[str], height: int = 300, per_row: int = 2):
    for start in range(0, len(names), per_row):
        cols = st.columns(per_row, gap="small")
        for col, chart_name in zip(cols, names[start:start+per_row]):
            builder, required = CHARTS[chart_name]
            with col:
                fig = chart_or_empty(df, required, chart_name, lambda b=builder: b(df), height)
                st.plotly_chart(
                    fig, use_container_width=True,
                    config={"displayModeBar": False, "responsive": True},
                    key=f"chart_{chart_name.replace(' ', '_').replace('.', '_')}",
                )

def flow_subset(df: pd.DataFrame, flow: str) -> pd.DataFrame:
    if "flowDesc" not in df.columns:
        return df.iloc[0:0]
    return df[df["flowDesc"].astype(str).str.strip().str.lower().eq(flow.lower())]

def country_summary(df: pd.DataFrame, flow: str | None = None) -> pd.DataFrame:
    data = flow_subset(df, flow) if flow else df
    if not {"partnerDesc", "primaryValue"}.issubset(data.columns):
        return pd.DataFrame()
    agg = {"primaryValue": "sum"}
    if "partnerISO" in data.columns:
        agg["partnerISO"] = "first"
    return data.groupby("partnerDesc", as_index=False, dropna=True).agg(agg).sort_values(
        "primaryValue", ascending=False
    )

def render_trade_map(df: pd.DataFrame, flow: str, title: str, height: int = 330):
    data = country_summary(df, flow)
    if data.empty:
        st.info("No country-level data is available for the selected filters.")
        return
    if "partnerISO" not in data.columns:
        st.warning("The country map requires an ISO3 country-code column (partnerISO) in Dim_Countries.")
        return
    data["partnerISO"] = data["partnerISO"].astype(str).str.upper().str.strip()
    data = data[data["partnerISO"].str.fullmatch(r"[A-Z]{3}", na=False)]
    if data.empty:
        st.warning("No valid ISO3 country codes were found. Check partnerISO in Dim_Countries.")
        return

    data = data.copy()
    data["Value_fmt"] = data["primaryValue"].map(compact)
    fig = px.choropleth(
        data,
        custom_data=["Value_fmt"],
        locations="partnerISO",
        color="primaryValue",
        hover_name="partnerDesc",
        color_continuous_scale=["#E3F5FB", "#005A9C", "#1B365D"],
        projection="natural earth",
        labels={"primaryValue": "Trade Value", "partnerISO": "ISO3"},
    )
    fig.update_layout(
        title=title,
        height=height,
        margin=dict(l=0, r=0, t=44, b=0),
        geo=dict(
            showframe=False, showcoastlines=True, coastlinecolor="#C9D3DC",
            showland=True, landcolor="#EEF2F6",
            showcountries=True, countrycolor="#FFFFFF",
            bgcolor="rgba(0,0,0,0)",
        ),
        coloraxis_colorbar=dict(title="Trade Value", exponentformat="B", showexponent="all"),
    )
    fig.update_traces(hovertemplate="<b>%{hovertext}</b><br>Trade Value: %{customdata[0]}<extra></extra>")
    fig = money_axis(fig)
    fig.update_layout(height=height, margin=dict(l=0, r=0, t=44, b=0))
    st.plotly_chart(fig, use_container_width=True,
                    config={"displayModeBar": False, "responsive": True})

def render_category_page(df: pd.DataFrame):
    if "Category_Name" not in df.columns:
        st.warning("Category_Name is missing from the analytical model.")
        return
    g = df.groupby(["Category_Name", "flowDesc"], as_index=False)["primaryValue"].sum()
    totals = g.groupby("Category_Name")["primaryValue"].sum().nlargest(12).index
    g = g[g["Category_Name"].isin(totals)]
    left, right = st.columns([1.35, 1])
    with left:
        fig = px.bar(g, x="primaryValue", y="Category_Name", color="flowDesc",
                     barmode="group", orientation="h",
                     color_discrete_map=FLOW_COLORS)
        fig.update_layout(title="Imports vs Exports by Category", height=310,
                          yaxis={"categoryorder": "total ascending"})
        st.plotly_chart(money_axis(fig), use_container_width=True,
                        config={"displayModeBar": False, "responsive": True})
    with right:
        total = g.groupby("Category_Name", as_index=False)["primaryValue"].sum()
        fig = px.pie(total, names="Category_Name", values="primaryValue", hole=.58)
        fig.update_layout(title="Category Share", height=520)
        st.plotly_chart(money_axis(fig), use_container_width=True,
                        config={"displayModeBar": False, "responsive": True})

def render_regions_countries(df: pd.DataFrame):
    left, right = st.columns(2)
    with left:
        if "Region" in df.columns:
            g = df.groupby(["Region", "flowDesc"], as_index=False)["primaryValue"].sum()
            fig = px.bar(g, x="primaryValue", y="Region", color="flowDesc",
                         barmode="group", orientation="h",
                         color_discrete_map=FLOW_COLORS)
            fig.update_layout(title="Trade by Region", height=300,
                              yaxis={"categoryorder": "total ascending"})
            st.plotly_chart(money_axis(fig), use_container_width=True,
                            config={"displayModeBar": False, "responsive": True})
    with right:
        countries = country_summary(df)
        if not countries.empty:
            fig = px.bar(countries.head(12).sort_values("primaryValue"),
                         x="primaryValue", y="partnerDesc", orientation="h",
                         color_discrete_sequence=[THEME["ocean"]])
            fig.update_layout(title="Top 12 Trading Countries", height=360)
            st.plotly_chart(money_axis(fig), use_container_width=True,
                            config={"displayModeBar": False, "responsive": True})

    if {"partnerDesc", "flowDesc", "primaryValue"}.issubset(df.columns):
        pivot = df.pivot_table(index="partnerDesc", columns="flowDesc",
                               values="primaryValue", aggfunc="sum", fill_value=0)
        pivot["Trade Balance"] = pivot.get("Export", 0) - pivot.get("Import", 0)
        table = pivot.reindex(pivot["Trade Balance"].abs().sort_values(ascending=False).head(15).index)
        table = table.reset_index()
        for c in table.columns[1:]:
            table[c] = table[c].map(compact)          # k / M / B
        st.markdown("#### Countries with the largest trade imbalance")
        st.dataframe(table, use_container_width=True, hide_index=True, height=230)

CHARTS = {
    "6.1 Exports vs Imports": (build_chart_61, ["flowDesc", "primaryValue"]),
    "6.2 Trade Balance": (build_chart_62, ["flowDesc", "primaryValue"]),
    "6.3 Export Coverage": (build_chart_63, ["flowDesc", "primaryValue"]),
    "6.4 Top Imported Products": (build_chart_64, ["flowDesc", "cmdDesc", "primaryValue"]),
    "6.5 Top Import Partners": (build_chart_65, ["flowDesc", "partnerDesc", "primaryValue"]),
    "6.6 Import Product Share": (build_chart_66, ["flowDesc", "Category_Name", "primaryValue"]),
    "6.7 Top Exported Products": (build_chart_67, ["flowDesc", "cmdDesc", "primaryValue"]),
    "6.8 Top Export Destinations": (build_chart_68, ["flowDesc", "partnerDesc", "primaryValue"]),
    "6.9 Export Product Share": (build_chart_69, ["flowDesc", "Category_Name", "primaryValue"]),
    "6.10 Product-Level Trade Balance": (build_chart_610, ["cmdDesc", "flowDesc", "primaryValue"]),
    "6.11 Product Imports vs Exports": (build_chart_611, ["cmdDesc", "flowDesc", "primaryValue"]),
    "6.12 Top Trading Partners": (build_chart_612, ["partnerDesc", "primaryValue"]),
    "6.13 Regional Trade": (build_chart_613, ["Region", "primaryValue"]),
    "6.14 Country Trade Balance": (build_chart_614, ["partnerDesc", "flowDesc", "primaryValue"]),
    "6.15 Annual Trade Value": (build_chart_615, ["Trade_Year", "flowDesc", "primaryValue"]),
    "6.16 Quantity & Net Weight": (build_chart_616, ["flowDesc", "qty", "netWgt"]),
    "6.17 Kg Price Trend": (build_chart_617, ["Year_Month", "flowDesc"]),
    "6.18 Monthly Trade Trend": (build_chart_618, ["Year_Month", "flowDesc", "primaryValue"]),
    "6.19 Seasonality": (build_chart_619, ["Trade_Month", "flowDesc", "primaryValue"]),
    "6.20 Trade Volatility": (build_chart_620, ["Year_Month", "flowDesc", "primaryValue"]),
}

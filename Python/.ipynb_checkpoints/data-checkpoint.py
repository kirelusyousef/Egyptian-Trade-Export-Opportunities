"""data.py - loads the Star Schema CSV files and builds the analytical model."""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

from config import COLUMN_ALIASES, FOREIGN_KEYS, PRIMARY_KEYS, TABLE_FILES  # noqa: F401


def normalize_columns(df: pd.DataFrame, table_name: str) -> pd.DataFrame:
    df = df.copy()
    lookup = {str(c).strip().lower(): c for c in df.columns}
    rename = {}
    for canonical, alternatives in COLUMN_ALIASES.get(table_name, {}).items():
        if canonical in df.columns:
            continue
        for candidate in [canonical] + alternatives:
            found = lookup.get(candidate.strip().lower())
            if found is not None:
                rename[found] = canonical
                break
    if rename:
        df = df.rename(columns=rename)
    return df


@st.cache_data(show_spinner="Loading Star Schema tables...")
def load_tables(data_folder: str) -> dict[str, pd.DataFrame]:
    folder = Path(data_folder)
    if not folder.exists():
        raise FileNotFoundError(
            f"Data folder not found: {folder}. Place the nine Star Schema CSV files in the project's data folder."
        )

    tables = {}
    missing = []
    for name, filename in TABLE_FILES.items():
        path = folder / filename
        if not path.is_file():
            missing.append(filename)
            continue
        try:
            df = pd.read_csv(path, low_memory=False, encoding="utf-8-sig")
        except UnicodeDecodeError:
            df = pd.read_csv(path, low_memory=False, encoding="cp1252")
        tables[name] = normalize_columns(df, name)

    if missing:
        raise FileNotFoundError("Missing CSV files: " + ", ".join(missing))

    required_fact = [
        "Date_ID", "Flow_ID", "Country_ID", "Item_ID",
        "qty", "netWgt", "primaryValue",
    ]
    missing_columns = [c for c in required_fact if c not in tables["fact"].columns]
    if missing_columns:
        raise ValueError(
            "Fact_EgyTrade.csv is missing required columns: "
            + ", ".join(missing_columns)
        )
    return tables


@st.cache_data(show_spinner="Preparing analytical model...")
def merge_model(tables: dict[str, pd.DataFrame]) -> pd.DataFrame:
    fact = tables["fact"].copy()

    merge_specs = [
        ("date", "Date_ID", "Date_ID"),
        ("flow", "Flow_ID", "Flow_ID"),
        ("countries", "Country_ID", "Country_ID"),
        ("region", "Region_ID", "Region_ID"),
        ("items", "Item_ID", "Item_ID"),
        ("category", "Category_Id", "Category_Id"),
        ("units", "Unit_ID", "Unit_ID"),
        ("rates", "Rate_ID", "Rate_ID"),
    ]

    for table_name, left_key, right_key in merge_specs:
        dim = tables.get(table_name)
        if dim is None or left_key not in fact.columns or right_key not in dim.columns:
            continue
        if right_key not in dim.columns:
            continue
        keep_cols = [c for c in dim.columns if c == right_key or c not in fact.columns]
        dim_use = dim[keep_cols].drop_duplicates(subset=[right_key])
        fact = fact.merge(
            dim_use, how="left", left_on=left_key, right_on=right_key,
            suffixes=("", f"_{table_name}"), validate="many_to_one"
        )

    # Ensure consistent analytical fields if dimensions have alternative labels.
    if "Trade_Date" not in fact.columns and "Trade_Date_date" in fact.columns:
        fact["Trade_Date"] = fact["Trade_Date_date"]
    if "flowDesc" not in fact.columns and "flowDesc_flow" in fact.columns:
        fact["flowDesc"] = fact["flowDesc_flow"]
    if "partnerDesc" not in fact.columns:
        for c in ["Country", "country", "partnerDesc_countries"]:
            if c in fact.columns:
                fact["partnerDesc"] = fact[c]
                break
    if "Region" not in fact.columns:
        for c in ["region", "Region_region"]:
            if c in fact.columns:
                fact["Region"] = fact[c]
                break
    if "cmdCode" not in fact.columns:
        for c in ["Hs_Code", "HS_Code", "cmdCode_items"]:
            if c in fact.columns:
                fact["cmdCode"] = fact[c]
                break
    if "cmdDesc" not in fact.columns:
        for c in ["Item_Desc", "Description", "cmdDesc_items"]:
            if c in fact.columns:
                fact["cmdDesc"] = fact[c]
                break
    if "Category_Name" not in fact.columns:
        for c in ["Category", "category", "Category_Name_category"]:
            if c in fact.columns:
                fact["Category_Name"] = fact[c]
                break
    if "qtyUnitAbbr" not in fact.columns:
        for c in ["Unit", "qtyUnitAbbr_units"]:
            if c in fact.columns:
                fact["qtyUnitAbbr"] = fact[c]
                break

    if "Trade_Date" in fact.columns:
        fact["Trade_Date"] = pd.to_datetime(fact["Trade_Date"], errors="coerce")
        fact["Trade_Year"] = fact["Trade_Date"].dt.year
        fact["Trade_Month"] = fact["Trade_Date"].dt.month
        fact["Year_Month"] = fact["Trade_Date"].dt.to_period("M").astype(str)

    for col in ["qty", "netWgt", "primaryValue", "Unit_Price", "Kg_Price",
                "Exchange_Rate", "Inflation_Rate"]:
        if col in fact.columns:
            fact[col] = pd.to_numeric(fact[col], errors="coerce")

    if "Unit_Price" not in fact.columns and {"primaryValue", "qty"}.issubset(fact.columns):
        fact["Unit_Price"] = fact["primaryValue"].div(fact["qty"].where(fact["qty"] != 0))
    if "Kg_Price" not in fact.columns and {"primaryValue", "netWgt"}.issubset(fact.columns):
        fact["Kg_Price"] = fact["primaryValue"].div(fact["netWgt"].where(fact["netWgt"] != 0))

    return fact


@st.cache_data(show_spinner="Preparing dashboard model...")
def prepare_dashboard(data_folder: str) -> tuple[dict[str, pd.DataFrame], pd.DataFrame]:
    tables = load_tables(data_folder)
    model = merge_model(tables)
    return tables, model

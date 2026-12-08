from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

LATEST_STAR_SCHEMA_DIR = Path(
    r"D:\courses\data analysis\Final Project\Egyptian-Trade-Export-Opportunities\Data\Star Schima"
)

DATA_DIR = LATEST_STAR_SCHEMA_DIR if LATEST_STAR_SCHEMA_DIR.exists() else BASE_DIR / "data"

ASSETS_DIR = BASE_DIR / "assets"

TEAM_DIR = ASSETS_DIR / "team"

PROJECT_NAME = "EGY_TRADE"

PROJECT_SUBTITLE = "Egyptian Foreign Trade Intelligence"

STUDY_PERIOD = "January 2021 – December 2025"

THEME = {
    "navy": "#1B365D",
    "ocean": "#005A9C",     # exports / primary accent
    "blue": "#A0E0EF",
    "sky": "#60C1E5",       # imports / secondary accent
    "mist": "#E3F5FB",
    "page": "#F4F6F9",
    "ink": "#17324A",
    "muted": "#6B7C8C",
    "white": "#FFFFFF",
    "positive": "#1E9E6A",
    "negative": "#E0564F",
    "warning": "#60C1E5",
}

FLOW_COLORS = {"Export": THEME["ocean"], "Import": THEME["sky"],
               "Exports": THEME["ocean"], "Imports": THEME["sky"]}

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

COLUMN_ALIASES = {
    "fact": {
        "Date_ID": ["date_id"],
        "Rate_ID": ["rate_id"],
        "Flow_ID": ["flow_id"],
        "Country_ID": ["country_id"],
        "Region_ID": ["region_id"],
        "Item_ID": ["item_id"],
        "Category_Id": ["category_id", "Category_ID"],
        "Unit_ID": ["unit_id"],
        "qty": ["quantity", "Qty"],
        "netWgt": ["netwgt", "NetWgt", "net_weight"],
        "primaryValue": ["PrimaryValue", "value", "Value", "Trade_Value"],
        "Unit_Price": ["unit_price", "UnitPrice"],
        "Kg_Price": ["kg_price", "KgPrice"],
    },
    "date": {
        "Date_ID": ["date_id"],
        "Trade_Date": ["trade_date", "date", "Date"],
        "Trade_Year": ["trade_year", "Year", "year"],
        "Trade_Month": ["trade_month", "Month", "month"],
        "Trade_Quarter": ["trade_quarter", "Quarter", "quarter"],
        "Month_Name": ["month_name"],
        "Year_Month": ["year_month"],
    },
    "rates": {
        "Rate_ID": ["rate_id"],
        "Trade_Date": ["trade_date", "date", "Date"],
        "Inflation_Rate": ["inflation_rate", "Inflation rate"],
        "Currency": ["currency"],
        "Exchange_Rate": ["exchange_rate", "Exchange rate"],
    },
    "flow": {
        "Flow_ID": ["flow_id", "Flow_Id"],
        "flowDesc": ["flowdesc", "FlowDesc", "Trade_Flow"],
        "flowCode": ["flowcode", "FlowCode"],
    },
    "countries": {
        "Country_ID": ["country_id", "Country_Id"],
        "partnerCode": ["PartnerCode", "partner_code"],
        "partnerISO": ["PartnerISO", "partnerISO", "ISO3"],
        "partnerDesc": ["Country", "country", "partnerDesc", "Partner"],
    },
    "region": {
        "Region_ID": ["region_id", "Region_Id"],
        "Region": ["region", "Region_Name", "region_name"],
    },
    "items": {
        "Item_ID": ["item_id", "Item_Id"],
        "cmdCode": ["CmdCode", "Hs_Code", "HS_Code", "hs_code"],
        "cmdDesc": ["CmdDesc", "Item_Desc", "Description", "item_desc"],
    },
    "category": {
        "Category_Id": ["category_id", "Category_ID"],
        "Category_Name": ["category_name", "Category", "category"],
    },
    "units": {
        "Unit_ID": ["unit_id"],
        "qtyUnitCode": ["QtyUnitCode", "qty_unit_code"],
        "qtyUnitAbbr": ["QtyUnitAbbr", "qty_unit_abbr"],
    },
}

PRIMARY_KEYS = {
    "date": "Date_ID",
    "rates": "Rate_ID",
    "flow": "Flow_ID",
    "countries": "Country_ID",
    "region": "Region_ID",
    "items": "Item_ID",
    "category": "Category_Id",
    "units": "Unit_ID",
}

FOREIGN_KEYS = {
    "Date_ID": ("date", "Date_ID"),
    "Rate_ID": ("rates", "Rate_ID"),
    "Flow_ID": ("flow", "Flow_ID"),
    "Country_ID": ("countries", "Country_ID"),
    "Region_ID": ("region", "Region_ID"),
    "Item_ID": ("items", "Item_ID"),
    "Category_Id": ("category", "Category_Id"),
    "Unit_ID": ("units", "Unit_ID"),
}

INSTRUCTOR = {"name": "Dr. Amal Mahmoud", "role": "PROJECT INSTRUCTOR",
              "photo": "instructor.jpg", "initials": "AM"}

TEAM_LEADER = {"name": "Kirelus Yousef Fathi Bishara", "role": "TEAM LEADER",
               "photo": "kirelus.jpg", "initials": "KY"}

TEAM_MEMBERS = [
    {"name": "Beniamin Masoud Felemon Poktor", "role": "TEAM MEMBER", "photo": "beniamin.jpg", "initials": "BM"},
    {"name": "Salwa AbdElFattah AbdElMonaem Ali", "role": "TEAM MEMBER", "photo": "salwa.jpg", "initials": "SA"},
    {"name": "Marian Ragaee Maher Fahem", "role": "TEAM MEMBER", "photo": "marian.jpg", "initials": "MR"},
    {"name": "Marwa Mohamed abd el aleem abozeid", "role": "TEAM MEMBER", "photo": "marwa.jpg", "initials": "MM"},
    {"name": "Nahla Hefny Mahmoud Ismail", "role": "TEAM MEMBER", "photo": "nahla.jpg", "initials": "NH"},
]

FILTER_KEYS = ["filter_search", "filter_year", "filter_flow", "filter_region",
               "filter_country", "filter_category"]

PAGES = [
    "Home",
    "Executive Overview",
    "Import Dashboard",
    "Export Dashboard",
    "Category Analysis",
    "Regions & Countries",
    "Data Model Validation",
]

PAGE_ICONS = {
    "Home": "🏠", "Executive Overview": "📊", "Import Dashboard": "📥",
    "Export Dashboard": "📤", "Category Analysis": "🧩",
    "Regions & Countries": "🌍", "Data Model Validation": "✅",
}

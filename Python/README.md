# EGY_TRADE — Egyptian Trade & Export Opportunities
Interactive Streamlit dashboard · January 2021 – December 2025 · PDF-template layout in the **light** palette (default). A Black & Gold dark variant is available with `EGY_TRADE_THEME=dark`.

Pages: **Introduction · Overview · Import · Export · Countries · Products · Exchange Rate**

## 1. Install & run
```bash
python -m venv .venv
.venv\Scripts\activate          # Windows   (macOS/Linux: source .venv/bin/activate)
pip install -r requirements.txt
streamlit run app.py
```
Open the URL Streamlit prints, in a desktop browser at **100 % zoom** (press F11 for full screen to get the full 1920 × 1080 canvas).

## 2. Folder structure
```
EGY_TRADE/
├── app.py                  # the whole dashboard
├── requirements.txt
├── README.md
├── .streamlit/config.toml  # light theme (config_dark.toml.example = optional dark palette)
├── assets/                 # hero image + 3 logos extracted from the PDF (Introduction page, sidebar)
│   ├── hero_water.jpg + ship.png (animated intro) · hero.jpg (static fallback) · 3 logos
└── data/                   # <-- put your Star Schema CSV files here (not included)
    ├── Fact_EgyTrade.csv   Dim_date.csv   Dim_rate.csv   Dim_Flow.csv
    └── Dim_Countries.csv   Dim_Regions.csv   Dim_Items.csv   Dim_Category.csv   Dim_Units.csv
```
## 3. Data placement
The app looks for the CSV folder in this order: environment variable `EGY_TRADE_DATA_DIR` → `STAR_SCHEMA_DIR`
(your original Windows path, kept in `app.py`) → `./data` → `./Data`.
```bash
set EGY_TRADE_DATA_DIR=D:\path\to\Star Schima        # Windows
export EGY_TRADE_DATA_DIR=/path/to/Star_Schema         # macOS / Linux
```
The data loader, column-alias handling, star-schema joins, KPI/analytics functions and the data-quality report are the
original ones from `app.py` (section "DATA SCHEMA / DATA ENGINE"). Missing optional tables (rates, category, units, regions)
are handled: the affected charts/KPIs show an explicit "unavailable" state; nothing is invented. Open **Data quality** (bottom of the
left panel) to see the checks and any missing files.

## 4. Using the dashboard
* Four header filters apply to every page: **Year** (multi), **Period** (from/to month), **Country** (multi), **Category** (names from the Category table; empty = All; the popover also holds an optional **HS product** filter that follows the selected categories). **↺ Reset** restores the default view.
* **Data model:** `Fact.Category_Id → Dim_Category.Category_Name`. Category charts/filters use this relationship directly (never the Items table); HS6 charts are labelled “(HS)”.
* Maps on *Countries* and *Products* have a **Total / Imports / Exports** switch. Import = orange, Export = blue; Egypt is marked in navy.
* Exchange-rate page: correlations are *associations*, not causal effects; the recommendations are rule-based text computed from the filtered numbers.
* Deep link to a page: `http://localhost:8501/?page=Products`.

## 5. How the 1920 × 1080 / no-scroll layout works
Every size in the code is written in *design pixels* for a 1920 × 1080 canvas (`GRID`, `build_css`, `GEOMETRY`) and converted to
`calc(var(--u) * N)` with `--u = min(100vw/1920, 100vh/1080)`. The dashboard therefore scales as one unit to any window,
keeps a 16:9 shape (letter-boxed), and Plotly charts resize natively (hover stays accurate — no CSS transforms).
Nothing relies on `overflow:hidden` to hide content; cards are sized so their content fits.

## 6. Changing the design
| What | Where in `app.py` |
|---|---|
| Colors / theme (edit `_LIGHT` to apply your palette; `_DARK` + `EGY_TRADE_THEME=dark` and `config_dark.toml.example` for the dark variant) | `COLORS`, `DONUT_COLORS`, `SERIES_COLORS` (section 02) |
| Layout sizes (sidebar, header, KPI row, gaps) | `GRID` |
| All CSS (sidebar, header pills, KPI cards, cards, intro page) | `BASE_CSS` |
| Chart heights per page | `GEOMETRY` (section 08) |
| Chart columns / widths per page | the `st.columns([...])` ratios in each `render_*` function |
| Team / instructor names | `INSTRUCTOR`, `TEAM` |
| Theme basics | `.streamlit/config.toml` |

## 7. Notes
* Instructor/team names come from page 1 of the PDF. (The original `app.py` listed "Kirelus Yousef" as instructor; the PDF lists him as Team Leader and Dr. Amal Mahmoud as Instructor — the PDF was followed.)
* The PDF's page 5 is a copy of page 4 (Export). The Countries page therefore reuses the Import/Export layout with country content.
* World maps load their topology from the Plotly CDN → internet access is required for maps (same as the original app). The Montserrat font is loaded from Google Fonts (falls back to Segoe UI / Arial offline).
* Memory: the merged model is held in memory once (≈2 GB for 1.5 M fact rows).

## 8. Tooltips & units
Every chart tooltip shows compact US$ values (`US$8.00K / US$8.00M / US$8.00B`). Only the displayed text is formatted; underlying values are untouched. KPI cards carry a hover title explaining K/M/B.

## 9. Intro animation
Pure CSS (`@keyframes sail`, 11 s ease-out, plays once; disabled under `prefers-reduced-motion`). No reruns, no JS. The ship sprite and water plate in `assets/` were cut from the PDF's banner photo.

## 10. Items / HS code link (Dim_Items)
`Fact.Item_ID → Dim_Items.Item_ID` supplies `cmdCode` (HS code) and `cmdDesc`. The loader now matches column names ignoring case/spaces/underscores
(`HS Code`, `HS_Code`, `HS6`, `Item Id` …), joins on clean text keys when the key types differ (text vs number), and restores HS leading zeros (`10121` → `010121`).
Open **Data quality → Items (HS code) link** to see whether the table was found, keyed, and how much of the Fact is linked. If HS codes are unavailable, the
Category popover shows exactly what is missing.

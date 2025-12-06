# IDF Mobility Access — Streamlit Storytelling App

## What this is
An interactive Streamlit dashboard exploring disparities in rail access across Île-de-France (metro, RER, tram, train, VAL), with KPIs, maps, project pipeline, and data quality checks. It follows the course brief: real open data, cleaning/feature engineering, narrative flow (problem → analysis → insights → implications), and multi-tab storytelling.

## Quickstart
1. Clone or open this repo.
2. Install Python deps:
   ```bash
   pip install -r requirements.txt
   ```
3. Run the app:
   ```bash
   streamlit run app.py
   ```
4. The browser opens automatically; if not, visit the shown localhost URL.

## Data used
- `data/stations.csv` — IDFM station locations/modes.
- `data/future_projects.csv` — IDFM projects (phases/status/modes) — published 2021, updated by the authority when new lines surface.
- `data/population.xlsx` — INSEE municipal population 2021.

All three are official open-data sources; missing fields are peripheral to the KPIs and maps.

## App structure (tabs)
- **Intro** — Problem statement, datasets, guiding questions.
- **Overview** — KPIs, modal mix, center–periphery gradient, distance distribution, population hotspots.
- **Spatial disparities** — Maps (hex density + stations), ring×mode, distance by mode, farthest stations, and stations-per-million-residents (approx. by department).
- **Future projects** — Outer-ring push map (new stations only), phase/mode breakdowns, status progression.
- **Data quality** — Missing/duplicate checks, spot checks for blind spots (e.g., Cergy), reassurance on data robustness.
- **Conclusions** — Synthesis, critiques (travel-time gaps), next moves.

## Features/choices (per brief)
- Streamlit with `streamlit-option-menu` for tabbed navigation.
- Pydeck maps with Carto basemaps; custom favicon in `assets/favicon.png`.
- Caching for data loading; lightweight feature engineering (lat/lon, rings, distance to center, dept guess).
- Storytelling paragraphs under each chart to guide the reader.

## Environment
- Python 3.10+ recommended.
- Install from `requirements.txt` (Streamlit, pandas, plotly, pydeck, openpyxl, etc.).

## Notes
- Future projects file dates from 2021 but is updated by the authority when new lines are published; currently no newer projects have appeared.
- Station-per-capita by department uses an approximate department guess from station coordinates (for visualization context only).

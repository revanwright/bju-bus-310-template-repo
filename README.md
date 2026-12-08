# BUS 310 RideShare Final Project

**Business question:** Do airport trips earn less fare per kilometer than non-airport trips across our four cities, and should the platform fix that gap with an airport surcharge, a long-trip pricing change, or no change?

**Segment:** Completed trips only (`status = 'completed'`, n = 16,827). An *airport trip* is one whose pickup **or** dropoff location has `zone_type = 'airport'` (5,808 trips). Every other completed trip is *non-airport* (11,019 trips).

**Interactive dashboard (main):** https://revanwright.github.io/bju-bus-310-template-repo/  
Scroll-driven story, live filters with an in-browser regression, a fare calculator and a surcharge simulator.

**Streamlit version (backup):** https://bus310-airport-fares.streamlit.app

## Answer in one paragraph

Airport trips earn $1.98 per km vs $2.42 for other trips, an 18% gap that is highly significant (Welch t = -24.4, p < 0.001). But the platform prices every zone with one formula: base fare = $2.50 + $1.10/km + $0.20/min, times the surge multiplier (regression R² = 1.00, airport term p = 0.48). Airport trips are about twice as long (26.5 km vs 13.5 km, never under 15 km) and long airport trips run faster, so the flat $2.50 and the per-minute charge are spread over more kilometers. Using controls that match the formula (1/distance, minutes per km, surge, city), on the 15+ km range where airport trips exist, the airport effect is **$0.00 per km (p = 0.93)**. The same holds in each of the four cities and for fare per minute (p = 0.75). Surge rates are the same for both groups (p = 0.43), and drivers cancel airport requests *less* often (4.1% vs 4.8%, p = 0.044). **Recommendation: no change.** Closing the raw gap would take an $11.88 surcharge per airport trip (23% of the average airport fare, about $69,000 across the data) to fix a gap the pricing does not create.

## How to re-run this project

The course database is included in this repo as `rideshare.db` and is always opened **read-only**.

1. Create and activate a Python 3.12 virtual environment:
   ```
   python3 -m venv .venv            # Windows: py -3.12 -m venv .venv
   source .venv/bin/activate        # Windows PowerShell: .venv\Scripts\Activate.ps1
   ```
2. Install dependencies:
   ```
   pip install -r requirements.txt
   ```
3. Run the whole analysis in order. This runs every saved query in `queries/` and rewrites the result files in `data/`:
   ```
   python analysis/run_all.py
   ```
   The first script checks the class baseline (16,827 completed trips, mean fare $35.93, SD $26.44) and stops if it does not match.
4. Launch the dashboards:
   ```
   streamlit run app.py                       # Streamlit version
   python -m http.server -d docs 8000         # interactive version, then open http://localhost:8000
   ```
   `analysis/09_export_web_data.py` (run by `run_all.py`) rebuilds `docs/data.json`, the trip-level file the interactive page reads.

## What each file does

| Step | Query | Script | Output in `data/` |
|---|---|---|---|
| Baseline check | `01_baseline_completed_fares.sql` | `01_baseline.py` | (prints only) |
| Central question: Welch t-test on fare per km | `02_completed_trips_with_zones.sql` | `02_central_ttest.py` | `fare_per_km_by_trip_type.csv`, `central_ttest.csv` |
| Branch 1: does trip length explain it? Fare formula, formula-matched regressions (robust SEs), distance bands | same | `03_distance_control.py` | `fare_formula.csv`, `airport_effect_models.csv`, `fare_per_km_by_distance_band.csv` |
| Branch 2: does the gap show up in all four cities? Raw t-test and controlled regression per city | same | `04_by_city.py` | `fare_per_km_by_city.csv` |
| Branch 3: do airport trips earn less per minute? | same | `05_per_minute.py` | `fare_per_minute.csv` |
| Branch 4: does surge pricing change the picture? | same | `06_surge.py` | `surge_by_trip_type.csv` |
| Branch 5: do drivers cancel airport trips more often? (chi-square) | `03_requested_trips_with_cancellations.sql` | `07_driver_cancellations.py` | `driver_cancellations.csv` |
| Decision sizing: what surcharge would close the raw gap? | `02_completed_trips_with_zones.sql` | `08_decision.py` | `decision_sizing.csv` |
| Export for the interactive page | `02_completed_trips_with_zones.sql` | `09_export_web_data.py` | `docs/data.json` |

`analysis/common.py` holds the shared read-only database connection and prints n and rows dropped after every filter.

## Project layout
- `queries/`: every SQL query relied on (one .sql file each)
- `analysis/`: Python scripts for statistical tests and models
- `data/`: small result files read by the dashboard
- `app.py`: Streamlit dashboard (backup version)
- `docs/`: the interactive dashboard (`index.html` + `data.json`), published with GitHub Pages
- `AGENTS.md`: standing instructions for the AI coding tool
- `AI_DISCLOSURE.md`: AI tool used, prompt summary, and AI-built parts

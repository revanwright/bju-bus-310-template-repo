# Project
BUS 310 RideShare analysis. Question: Do airport trips earn less fare per kilometer than non-airport trips across our four cities, and should the platform fix that gap with an airport surcharge, a long-trip pricing change, or no change?
Segment: completed trips only (status = 'completed', n = 16,827). Airport trip = pickup OR dropoff zone_type is 'airport' (5,808); all others non-airport (11,019).
Database: rideshare.db in the repo root, opened read-only (file:rideshare.db?mode=ro).

# Rules
- The database is read-only. Never try to change it.
- Save every SQL query I rely on as a .sql file in queries/.
- Run t-tests, chi-squared and regression in Python (analysis/), not in SQL.
- After every filter or join, report n and how many rows were dropped.
- Before new work, reproduce the baseline: 16,827 completed trips, mean fare $35.93, SD $26.44.
- Never write passwords or keys into files.
- Keep requirements.txt and README.md up to date.

# Commands
- Install: pip install -r requirements.txt
- Re-run analysis: python analysis/run_all.py
- Dashboard: streamlit run app.py
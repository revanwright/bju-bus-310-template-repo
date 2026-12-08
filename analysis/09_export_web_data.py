"""Export trip-level data and summary results for the interactive web story (docs/).

Writes docs/data.json: one compact column per field for every completed trip,
plus the headline results already saved in data/ so the page and the analysis
always agree. Database is opened read-only through common.completed_trips().
"""
import json
from pathlib import Path

import pandas as pd

from common import DATA, ROOT, completed_trips

DOCS = ROOT / "docs"
DOCS.mkdir(exist_ok=True)

df = completed_trips()
print(f"Exporting n = {len(df):,} completed trips")

cities = sorted(df["pickup_city"].unique())
trips = {
    "city": df["pickup_city"].map({c: i for i, c in enumerate(cities)}).astype(int).tolist(),
    "airport": df["airport_trip"].astype(int).tolist(),
    "km": df["distance_km"].round(2).tolist(),
    "min": df["duration_mins"].round(2).tolist(),
    "surge": df["surge_multiplier"].round(2).tolist(),
    "fare": df["total_fare"].round(2).tolist(),
}


def records(name: str) -> list[dict]:
    return pd.read_csv(DATA / name).to_dict(orient="records")


summary = {
    "by_type": records("fare_per_km_by_trip_type.csv"),
    "ttest": records("central_ttest.csv")[0],
    "models": records("airport_effect_models.csv"),
    "formula": records("fare_formula.csv"),
    "cities": records("fare_per_km_by_city.csv"),
    "per_min": records("fare_per_minute.csv")[0],
    "surge": records("surge_by_trip_type.csv"),
    "cancels": records("driver_cancellations.csv"),
    "decision": records("decision_sizing.csv")[0],
}

out = {"cities": cities, "n": len(df), "trips": trips, "summary": summary}
path = DOCS / "data.json"
path.write_text(json.dumps(out, separators=(",", ":")))
print(f"Wrote {path.relative_to(ROOT)} ({path.stat().st_size / 1024:.0f} KB)")

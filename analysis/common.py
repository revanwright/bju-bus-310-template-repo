"""Shared helpers: open the RideShare database read-only and run saved queries."""
from pathlib import Path
import sqlite3

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
DB_PATH = ROOT / "rideshare.db"
QUERIES = ROOT / "queries"
DATA = ROOT / "data"
DATA.mkdir(exist_ok=True)


def run_query(filename: str) -> pd.DataFrame:
    """Run a saved .sql file from queries/ against a read-only connection."""
    sql = (QUERIES / filename).read_text()
    with sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True) as conn:
        df = pd.read_sql(sql, conn)
    print(f"[{filename}] returned n = {len(df):,} rows")
    return df


def report_filter(before: int, after: int, label: str) -> None:
    """Report n and rows dropped after every filter or join (AGENTS.md rule)."""
    print(f"  {label}: n = {after:,} (dropped {before - after:,})")


def completed_trips() -> pd.DataFrame:
    """Completed trips with the airport flag and per-km / per-minute fares."""
    df = run_query("02_completed_trips_with_zones.sql")
    n0 = len(df)
    df = df[(df["distance_km"] > 0) & (df["duration_mins"] > 0)].copy()
    report_filter(n0, len(df), "positive distance and duration")
    df["airport_trip"] = (df["pickup_zone_type"] == "airport") | (
        df["dropoff_zone_type"] == "airport"
    )
    df["trip_type"] = df["airport_trip"].map({True: "Airport", False: "Non-airport"})
    df["fare_per_km"] = df["total_fare"] / df["distance_km"]
    df["fare_per_min"] = df["total_fare"] / df["duration_mins"]
    df["surged"] = df["surge_multiplier"] > 1
    # Terms that match the fare formula (flat base fee spread over the trip)
    df["inv_km"] = 1 / df["distance_km"]
    df["min_per_km"] = df["duration_mins"] / df["distance_km"]
    df["inv_min"] = 1 / df["duration_mins"]
    df["km_per_min"] = df["distance_km"] / df["duration_mins"]
    return df

"""Decision sizing: what would it take to 'close' the raw airport gap?

If the platform priced airport trips to match the non-airport fare per km,
how much extra would each airport rider pay, and in total?
"""
import pandas as pd

from common import DATA, completed_trips

df = completed_trips()
air = df[df["airport_trip"]]
non = df[~df["airport_trip"]]
gap_per_km = non["fare_per_km"].mean() - air["fare_per_km"].mean()
surcharge_per_trip = gap_per_km * air["distance_km"].mean()
out = pd.DataFrame([{
    "airport_trips": len(air),
    "raw_gap_per_km": gap_per_km,
    "mean_airport_km": air["distance_km"].mean(),
    "surcharge_needed_per_trip": surcharge_per_trip,
    "surcharge_as_pct_of_airport_fare": surcharge_per_trip / air["total_fare"].mean(),
    "total_extra_charged_to_riders": surcharge_per_trip * len(air),
}]).round(3)
out.to_csv(DATA / "decision_sizing.csv", index=False)
print(out.T.to_string(header=False))

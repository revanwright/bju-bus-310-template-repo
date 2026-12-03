"""Step 2 (central question): do airport trips earn less fare per km?

Welch two-sample t-test (unequal variances) on fare per km,
airport vs. non-airport completed trips.
"""
import pandas as pd
from scipy import stats

from common import DATA, completed_trips

df = completed_trips()
air = df.loc[df["airport_trip"], "fare_per_km"]
non = df.loc[~df["airport_trip"], "fare_per_km"]
t, p = stats.ttest_ind(air, non, equal_var=False)

summary = (
    df.groupby("trip_type")
    .agg(trips=("trip_id", "count"), mean_fare=("total_fare", "mean"),
         mean_km=("distance_km", "mean"), mean_fare_per_km=("fare_per_km", "mean"),
         sd_fare_per_km=("fare_per_km", "std"), mean_fare_per_min=("fare_per_min", "mean"))
    .round(3).reset_index()
)
summary.to_csv(DATA / "fare_per_km_by_trip_type.csv", index=False)
print(summary.to_string(index=False))
gap = air.mean() - non.mean()
print(f"\nGap (airport - non-airport): ${gap:.3f} per km "
      f"({gap / non.mean():.1%}) | Welch t = {t:.2f}, p = {p:.2e}")
pd.DataFrame([{"test": "Welch t-test, fare per km", "airport_mean": air.mean(),
               "non_airport_mean": non.mean(), "gap": gap, "t": t, "p_value": p,
               "n_airport": len(air), "n_non_airport": len(non)}]).round(4).to_csv(
    DATA / "central_ttest.csv", index=False)

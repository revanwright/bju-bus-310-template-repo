"""Branch 5: do drivers cancel airport trips more often? (chi-square)

Uses every finished request (completed or cancelled); in-progress trips are
excluded in the SQL because their outcome is unknown.
"""
import pandas as pd
from scipy import stats

from common import DATA, run_query

df = run_query("03_requested_trips_with_cancellations.sql")
df["trip_type"] = ((df["pickup_zone_type"] == "airport") | (df["dropoff_zone_type"] == "airport")).map(
    {True: "Airport", False: "Non-airport"})
df["driver_cancelled"] = df["cancelled_by"].eq("driver")
ct = pd.crosstab(df["trip_type"], df["driver_cancelled"])
chi2, p, dof, _ = stats.chi2_contingency(ct)
out = (df.groupby("trip_type").agg(requests=("trip_id", "count"),
                                    driver_cancel_rate=("driver_cancelled", "mean"))
       .round(4).reset_index())
out["chi_square"] = round(chi2, 3)
out["p_value"] = round(p, 4)
out.to_csv(DATA / "driver_cancellations.csv", index=False)
print(out.to_string(index=False))

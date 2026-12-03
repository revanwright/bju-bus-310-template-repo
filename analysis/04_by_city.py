"""Branch 2: does the airport gap show up in all four cities?

Raw Welch t-test per city, then the same formula-matched regression used in
03_distance_control.py (trips 15+ km, controls for 1/distance, minutes per km
and surge) run inside each city.
"""
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

from common import DATA, completed_trips

df = completed_trips()
min_airport_km = df.loc[df["airport_trip"], "distance_km"].min()
rows = []
for city, g in df.groupby("pickup_city"):
    air, non = g.loc[g["airport_trip"], "fare_per_km"], g.loc[~g["airport_trip"], "fare_per_km"]
    t, p = stats.ttest_ind(air, non, equal_var=False)
    ov = g[g["distance_km"] >= min_airport_km]
    m = smf.ols("fare_per_km ~ airport_trip + inv_km + min_per_km + surge_multiplier",
                data=ov).fit(cov_type="HC1")
    rows.append({"city": city, "n_airport": len(air), "n_non_airport": len(non),
                 "airport_fare_per_km": air.mean(), "non_airport_fare_per_km": non.mean(),
                 "raw_gap": air.mean() - non.mean(), "raw_p_value": p,
                 "controlled_gap": m.params["airport_trip[T.True]"],
                 "controlled_p_value": m.pvalues["airport_trip[T.True]"]})
out = pd.DataFrame(rows).round(4)
out.to_csv(DATA / "fare_per_km_by_city.csv", index=False)
print(out.to_string(index=False))

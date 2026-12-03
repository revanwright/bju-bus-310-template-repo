"""Branch 2: does the airport gap show up in all four cities? (Welch t-test per city)"""
import pandas as pd
from scipy import stats

from common import DATA, completed_trips

df = completed_trips()
rows = []
for city, g in df.groupby("pickup_city"):
    air, non = g.loc[g["airport_trip"], "fare_per_km"], g.loc[~g["airport_trip"], "fare_per_km"]
    t, p = stats.ttest_ind(air, non, equal_var=False)
    rows.append({"city": city, "n_airport": len(air), "n_non_airport": len(non),
                 "airport_fare_per_km": air.mean(), "non_airport_fare_per_km": non.mean(),
                 "gap": air.mean() - non.mean(), "t": t, "p_value": p})
out = pd.DataFrame(rows).round(4)
out.to_csv(DATA / "fare_per_km_by_city.csv", index=False)
print(out.to_string(index=False))

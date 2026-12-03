"""Branch 1: is the airport gap real, or just because airport trips are long?

(a) Recover the fare formula with regression: does it have an airport term?
(b) Regress fare per km on airport flag, controlling for log(distance),
    surge and city.
(c) Compare fare per km within distance bands.
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf

from common import DATA, completed_trips

df = completed_trips()

# (a) Fare formula. total_fare = base_fare x surge_multiplier, so model base_fare.
formula = smf.ols("base_fare ~ distance_km + duration_mins + airport_trip", data=df).fit()
print("Fare formula (base_fare):")
print(formula.params.round(4).to_string(), f"\nR-squared = {formula.rsquared:.6f}")
print(f"Airport term p-value = {formula.pvalues['airport_trip[T.True]']:.3f} (no airport pricing)\n")

# (b) Fare per km with controls.
raw = smf.ols("fare_per_km ~ airport_trip", data=df).fit()
ctrl = smf.ols(
    "fare_per_km ~ airport_trip + np.log(distance_km) + surge_multiplier + C(pickup_city)",
    data=df,
).fit()
rows = []
for name, m in [("Raw (no controls)", raw), ("Controlling for distance, surge, city", ctrl)]:
    rows.append({"model": name, "airport_effect_per_km": m.params["airport_trip[T.True]"],
                 "p_value": m.pvalues["airport_trip[T.True]"], "r_squared": m.rsquared,
                 "n": int(m.nobs)})
models = pd.DataFrame(rows).round(4)
models.to_csv(DATA / "airport_effect_models.csv", index=False)
print(models.to_string(index=False))
print("\nControlled model:\n", ctrl.summary().tables[1])

pd.DataFrame({"term": formula.params.index, "coefficient": formula.params.values,
              "p_value": formula.pvalues.values}).round(4).to_csv(
    DATA / "fare_formula.csv", index=False)

# (c) Distance bands.
df["distance_band"] = pd.cut(df["distance_km"], [0, 10, 20, 30, 40, 70],
                             labels=["0-10 km", "10-20 km", "20-30 km", "30-40 km", "40+ km"])
bands = (df.groupby(["distance_band", "trip_type"], observed=True)
         .agg(trips=("trip_id", "count"), mean_fare_per_km=("fare_per_km", "mean"))
         .round(3).reset_index())
bands.to_csv(DATA / "fare_per_km_by_distance_band.csv", index=False)
print("\n", bands.to_string(index=False))

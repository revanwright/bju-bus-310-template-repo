"""Branch 1: is the airport gap real, or just because airport trips are long?

(a) Recover the fare formula with regression: does it have an airport term?
(b) Regress fare per km on the airport flag with controls that match the
    formula. Since base fare = $2.50 + $1.10/km + $0.20/min (times surge),
    fare per km = surge x ($2.50 x 1/km + $1.10 + $0.20 x minutes per km).
    So the right distance control is 1/distance, not distance itself.
(c) Repeat on the distance range where airport trips actually exist (15+ km).
(d) Compare fare per km within distance bands.
"""
import pandas as pd
import statsmodels.formula.api as smf

from common import DATA, completed_trips, report_filter

df = completed_trips()

# (a) Fare formula. total_fare = base_fare x surge_multiplier, so model base_fare.
formula = smf.ols("base_fare ~ distance_km + duration_mins + airport_trip", data=df).fit()
print("Fare formula (base_fare):")
print(formula.params.round(4).to_string(), f"\nR-squared = {formula.rsquared:.6f}")
print(f"Airport term p-value = {formula.pvalues['airport_trip[T.True]']:.3f} (no airport pricing)\n")
pd.DataFrame({"term": formula.params.index, "coefficient": formula.params.values,
              "p_value": formula.pvalues.values}).round(4).to_csv(DATA / "fare_formula.csv", index=False)

# (c) Overlap: the shortest airport trip sets the comparable range.
min_airport_km = df.loc[df["airport_trip"], "distance_km"].min()
overlap = df[df["distance_km"] >= min_airport_km]
report_filter(len(df), len(overlap), f"trips of {min_airport_km:.0f}+ km (shortest airport trip)")

# (b) + (c) Models. Robust (HC1) standard errors.
specs = [
    ("1. Raw gap, no controls", df, "fare_per_km ~ airport_trip"),
    ("2. Control 1/distance, surge, city", df,
     "fare_per_km ~ airport_trip + inv_km + surge_multiplier + C(pickup_city)"),
    (f"3. Same, only trips {min_airport_km:.0f}+ km", overlap,
     "fare_per_km ~ airport_trip + inv_km + surge_multiplier + C(pickup_city)"),
    (f"4. Also control minutes per km ({min_airport_km:.0f}+ km)", overlap,
     "fare_per_km ~ airport_trip + inv_km + min_per_km + surge_multiplier + C(pickup_city)"),
]
rows = []
for name, data, f in specs:
    m = smf.ols(f, data=data).fit(cov_type="HC1")
    lo, hi = m.conf_int().loc["airport_trip[T.True]"]
    rows.append({"model": name, "airport_effect_per_km": m.params["airport_trip[T.True]"],
                 "ci_low": lo, "ci_high": hi, "p_value": m.pvalues["airport_trip[T.True]"],
                 "r_squared": m.rsquared, "n": int(m.nobs)})
models = pd.DataFrame(rows).round(4)
models.to_csv(DATA / "airport_effect_models.csv", index=False)
print(models.to_string(index=False))

# (d) Distance bands.
df["distance_band"] = pd.cut(df["distance_km"], [0, 15, 20, 30, 40, 70], right=False,
                             labels=["Under 15 km", "15-20 km", "20-30 km", "30-40 km", "40+ km"])
bands = (df.groupby(["distance_band", "trip_type"], observed=True)
         .agg(trips=("trip_id", "count"), mean_fare_per_km=("fare_per_km", "mean"),
              mean_min_per_km=("min_per_km", "mean"))
         .round(3).reset_index())
bands.to_csv(DATA / "fare_per_km_by_distance_band.csv", index=False)
print("\n", bands.to_string(index=False))

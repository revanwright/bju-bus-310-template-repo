"""Branch 3: do airport trips earn less per minute too?

Raw Welch t-test, then a regression with controls that match the fare
formula: fare per minute = surge x ($2.50 x 1/min + $1.10 x km per min + $0.20).
"""
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

from common import DATA, completed_trips

df = completed_trips()
air, non = df.loc[df["airport_trip"], "fare_per_min"], df.loc[~df["airport_trip"], "fare_per_min"]
t, p = stats.ttest_ind(air, non, equal_var=False)
ctrl = smf.ols("fare_per_min ~ airport_trip + inv_min + km_per_min + surge_multiplier + C(pickup_city)",
               data=df).fit(cov_type="HC1")
out = pd.DataFrame([{
    "airport_fare_per_min": air.mean(), "non_airport_fare_per_min": non.mean(),
    "raw_gap": air.mean() - non.mean(), "t": t, "p_value": p,
    "gap_controlling_for_trip_length_and_speed": ctrl.params["airport_trip[T.True]"],
    "controlled_p_value": ctrl.pvalues["airport_trip[T.True]"],
}]).round(4)
out.to_csv(DATA / "fare_per_minute.csv", index=False)
print(out.T.to_string(header=False))

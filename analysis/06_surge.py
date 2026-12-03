"""Branch 4: does surge pricing change the picture?

Compare how often airport vs non-airport trips surge (chi-square), and show the
airport effect on fare per km with and without the surge control.
"""
import numpy as np
import pandas as pd
import statsmodels.formula.api as smf
from scipy import stats

from common import DATA, completed_trips

df = completed_trips()
ct = pd.crosstab(df["trip_type"], df["surged"])
chi2, p, dof, _ = stats.chi2_contingency(ct)
share = df.groupby("trip_type").agg(trips=("trip_id", "count"),
                                     share_surged=("surged", "mean"),
                                     mean_surge=("surge_multiplier", "mean")).round(4)
print(share.to_string(), f"\nChi-square = {chi2:.2f}, df = {dof}, p = {p:.3f}")

no_surge = smf.ols("fare_per_km ~ airport_trip + np.log(distance_km)", data=df).fit()
with_surge = smf.ols("fare_per_km ~ airport_trip + np.log(distance_km) + surge_multiplier", data=df).fit()
share["airport_effect_without_surge_control"] = no_surge.params["airport_trip[T.True]"]
share["airport_effect_with_surge_control"] = with_surge.params["airport_trip[T.True]"]
share["chi_square_p_value"] = p
share.round(4).reset_index().to_csv(DATA / "surge_by_trip_type.csv", index=False)
print(f"Airport effect per km: {no_surge.params['airport_trip[T.True]']:.3f} without surge control, "
      f"{with_surge.params['airport_trip[T.True]']:.3f} with it")

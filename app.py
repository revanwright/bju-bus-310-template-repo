"""BUS 310 RideShare dashboard: do airport trips really earn less per km?

Reads only the small result files in data/ (built by analysis/run_all.py).
"""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parent / "data"
load = lambda name: pd.read_csv(DATA / name)

by_type = load("fare_per_km_by_trip_type.csv").set_index("trip_type")
ttest = load("central_ttest.csv").iloc[0]
models = load("airport_effect_models.csv")
formula = load("fare_formula.csv").set_index("term")["coefficient"]
bands = load("fare_per_km_by_distance_band.csv")
cities = load("fare_per_km_by_city.csv")
per_min = load("fare_per_minute.csv").iloc[0]
surge = load("surge_by_trip_type.csv").set_index("trip_type")
cancels = load("driver_cancellations.csv").set_index("trip_type")
decision = load("decision_sizing.csv").iloc[0]

st.set_page_config(page_title="Airport fare per km", layout="wide")
st.title("Do airport trips earn less per kilometer?")
st.caption("BUS 310 RideShare final project · Evan Wright · completed trips only (n = 16,827)")

st.markdown(
    "**Question:** Do airport trips earn less fare per kilometer than non-airport trips across our "
    "four cities, and should the platform fix that gap with an airport surcharge, a long-trip "
    "pricing change, or no change?"
)

st.success(
    "**Recommendation: no change.** Airport trips look 18% cheaper per km, but the fare formula "
    "has no airport term at all. The gap comes from long trips spreading the same $2.50 base fee "
    f"over more kilometers. Closing it would mean charging airport riders about "
    f"${decision['surcharge_needed_per_trip']:.2f} more per trip to fix a problem the pricing does not have."
)

# KPIs
c1, c2, c3, c4 = st.columns(4)
c1.metric("Airport fare per km", f"${by_type.loc['Airport', 'mean_fare_per_km']:.2f}",
          f"{ttest['gap']:+.2f} vs non-airport", delta_color="off")
c2.metric("Non-airport fare per km", f"${by_type.loc['Non-airport', 'mean_fare_per_km']:.2f}")
ctrl = models.iloc[1]
c3.metric("Airport effect after controls", f"{ctrl['airport_effect_per_km']:+.2f} $/km",
          "distance, surge, city held equal", delta_color="off")
c4.metric("Avg airport trip length", f"{by_type.loc['Airport', 'mean_km']:.1f} km",
          f"vs {by_type.loc['Non-airport', 'mean_km']:.1f} km non-airport", delta_color="off")

st.divider()
left, right = st.columns(2)

with left:
    st.subheader("1. The raw gap is real and significant")
    raw = by_type.reset_index()
    st.altair_chart(
        alt.Chart(raw).mark_bar().encode(
            x=alt.X("trip_type:N", title=None),
            y=alt.Y("mean_fare_per_km:Q", title="Mean fare per km ($)"),
            color=alt.Color("trip_type:N", legend=None),
            tooltip=["trip_type", "trips", "mean_fare_per_km", "mean_km"],
        ),
        width="stretch",
    )
    st.caption(f"Welch t-test: t = {ttest['t']:.1f}, p < 0.001. "
               f"{int(ttest['n_airport']):,} airport vs {int(ttest['n_non_airport']):,} non-airport trips.")

with right:
    st.subheader("2. But it disappears when you compare equal distances")
    st.altair_chart(
        alt.Chart(bands).mark_line(point=True).encode(
            x=alt.X("distance_band:N", sort=None, title="Trip distance"),
            y=alt.Y("mean_fare_per_km:Q", title="Mean fare per km ($)", scale=alt.Scale(zero=False)),
            color=alt.Color("trip_type:N", title=None),
            tooltip=["distance_band", "trip_type", "trips", "mean_fare_per_km"],
        ),
        width="stretch",
    )
    st.caption("Fare per km falls as trips get longer for everyone. Airport trips are never under 10 km, "
               "so the raw average compares long airport trips to a pool full of short city hops.")

st.subheader("3. Why: one fare formula for every zone")
st.markdown(
    f"Regression recovers the pricing rule exactly (R² = 1.00): **base fare = "
    f"${formula['Intercept']:.2f} + ${formula['distance_km']:.2f}/km + "
    f"${formula['duration_mins']:.2f}/min**, then multiplied by surge. The airport term is "
    f"{formula['airport_trip[T.True]']:.2f} (not significant). Divide that formula by distance and "
    "the $2.50 base fee shrinks per km as trips get longer, which is the whole gap."
)
st.dataframe(models.rename(columns={"airport_effect_per_km": "airport effect ($/km)"}),
             hide_index=True, width="stretch")

st.divider()
a, b, c = st.columns(3)
with a:
    st.subheader("By city")
    st.dataframe(cities[["city", "airport_fare_per_km", "non_airport_fare_per_km", "gap", "p_value"]]
                 .round(3), hide_index=True, width="stretch")
    st.caption("The raw gap appears in all four cities, but is not significant in Los Angeles.")
with b:
    st.subheader("Per minute and surge")
    st.markdown(
        f"- Per minute: airport ${per_min['airport_fare_per_min']:.2f} vs "
        f"${per_min['non_airport_fare_per_min']:.2f} raw, but "
        f"**{per_min['gap_controlling_for_duration']:+.2f}** after controlling for trip length.\n"
        f"- Surge: {surge.loc['Airport', 'share_surged']:.1%} of airport trips surge vs "
        f"{surge.loc['Non-airport', 'share_surged']:.1%} (chi-square p = "
        f"{surge.loc['Airport', 'chi_square_p_value']:.2f}). Surge does not explain it."
    )
with c:
    st.subheader("Do drivers avoid airport trips?")
    st.markdown(
        f"No. Drivers cancel **{cancels.loc['Airport', 'driver_cancel_rate']:.1%}** of airport requests "
        f"vs **{cancels.loc['Non-airport', 'driver_cancel_rate']:.1%}** of others "
        f"(chi-square p = {cancels.loc['Airport', 'p_value']:.3f})."
    )

st.divider()
st.subheader("What the decision costs")
st.markdown(
    f"Matching the non-airport rate would take a **${decision['surcharge_needed_per_trip']:.2f}** surcharge "
    f"per airport trip ({decision['surcharge_as_pct_of_airport_fare']:.0%} of the average airport fare), "
    f"about **${decision['total_extra_charged_to_riders']:,.0f}** across the "
    f"{int(decision['airport_trips']):,} airport trips in the data. "
    "A long-trip pricing change would hit every long trip the same way, airport or not. "
    "Since airport trips earn slightly more per km at equal distance and drivers do not avoid them, "
    "neither change is justified by this data."
)
st.caption("Limits: the data has no driver costs such as empty return trips from airports or airport "
           "queue time. If those matter, a driver-side airport bonus is the question to test next.")

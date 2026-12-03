"""BUS 310 RideShare dashboard: do airport trips really earn less per km?

Reads only the small result files in data/ (built by analysis/run_all.py).
"""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parent / "data"


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA / name)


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

AIRPORT, OTHER = "#1f6feb", "#9aa4b2"
color_scale = alt.Scale(domain=["Airport", "Non-airport"], range=[AIRPORT, OTHER])

st.set_page_config(page_title="Airport fare per km | BUS 310", layout="wide")
st.title("Do airport trips earn less per kilometer?")
st.caption("BUS 310 RideShare final project · Evan Wright · completed trips, n = 16,827")

st.markdown(
    "**Question:** Do airport trips earn less fare per kilometer than non-airport trips across our "
    "four cities, and should the platform fix that gap with an airport surcharge, a long-trip "
    "pricing change, or no change?"
)

final = models.iloc[-1]


def money(x: float) -> str:
    x = 0.0 if abs(x) < 0.005 else x
    return f"-${abs(x):.2f}" if x < 0 else f"${x:.2f}"


st.success(
    f"**Recommendation: no change.** Airport trips look {abs(ttest['gap']) / ttest['non_airport_mean']:.0%} "
    "cheaper per km, but the platform prices every zone with the same formula. The gap exists only "
    "because airport trips are long and fast, which spreads the flat $2.50 base fee and the per-minute "
    f"charge over more kilometers. At equal distance and speed the gap is {money(final['airport_effect_per_km'])} "
    f"per km (p = {final['p_value']:.2f}). A surcharge would charge airport riders about "
    f"${decision['surcharge_needed_per_trip']:.2f} more per trip to fix a gap the pricing does not create."
)

c1, c2, c3, c4 = st.columns(4)
c1.metric("Airport fare per km", money(by_type.loc["Airport", "mean_fare_per_km"]))
c1.caption(f"{money(ttest['gap'])} per km vs non-airport (raw)")
c2.metric("Non-airport fare per km", money(by_type.loc["Non-airport", "mean_fare_per_km"]))
c2.caption(f"{int(ttest['n_non_airport']):,} trips")
c3.metric("Gap at equal distance and speed", money(final["airport_effect_per_km"]))
c3.caption(f"p = {final['p_value']:.2f}, not significant")
c4.metric("Average airport trip", f"{by_type.loc['Airport', 'mean_km']:.1f} km")
c4.caption(f"vs {by_type.loc['Non-airport', 'mean_km']:.1f} km for non-airport trips")

st.divider()

# 1 + 2: raw gap and distance bands
left, right = st.columns(2)
with left:
    st.subheader("1. The raw gap is real")
    raw = by_type.reset_index()
    st.altair_chart(
        alt.Chart(raw).mark_bar(size=70).encode(
            x=alt.X("trip_type:N", title=None, axis=alt.Axis(labelAngle=0)),
            y=alt.Y("mean_fare_per_km:Q", title="Mean fare per km ($)"),
            color=alt.Color("trip_type:N", scale=color_scale, legend=None),
            tooltip=[alt.Tooltip("trip_type:N", title="Trip type"),
                     alt.Tooltip("trips:Q", title="Trips", format=","),
                     alt.Tooltip("mean_fare_per_km:Q", title="Fare per km", format="$.3f"),
                     alt.Tooltip("mean_km:Q", title="Avg km", format=".1f")],
        ).properties(height=320),
        width="stretch",
    )
    st.caption(f"Welch t-test: t = {ttest['t']:.1f}, p < 0.001 "
               f"({int(ttest['n_airport']):,} airport vs {int(ttest['n_non_airport']):,} non-airport trips).")

with right:
    st.subheader("2. Fare per km falls with distance for everyone")
    st.altair_chart(
        alt.Chart(bands).mark_line(point=alt.OverlayMarkDef(size=80)).encode(
            x=alt.X("distance_band:N", sort=None, title="Trip distance", axis=alt.Axis(labelAngle=0)),
            y=alt.Y("mean_fare_per_km:Q", title="Mean fare per km ($)", scale=alt.Scale(zero=False)),
            color=alt.Color("trip_type:N", scale=color_scale, title=None,
                            legend=alt.Legend(orient="top")),
            tooltip=[alt.Tooltip("distance_band:N", title="Distance"),
                     alt.Tooltip("trip_type:N", title="Trip type"),
                     alt.Tooltip("trips:Q", title="Trips", format=","),
                     alt.Tooltip("mean_fare_per_km:Q", title="Fare per km", format="$.3f"),
                     alt.Tooltip("mean_min_per_km:Q", title="Minutes per km", format=".2f")],
        ).properties(height=320),
        width="stretch",
    )
    st.caption("No airport trip is shorter than 15 km, so the raw average compares long airport trips "
               "with a pool that includes 7,072 short city trips. Long airport trips also run faster "
               "(about 1 minute per km at 40+ km vs 1.7), so they collect less of the per-minute charge.")

# 3: the gap shrinks to zero
st.subheader("3. Compare like with like and the gap disappears")
plot_models = models.copy()
st.altair_chart(
    (
        alt.Chart(plot_models).mark_rule(strokeWidth=3, color=AIRPORT).encode(
            y=alt.Y("model:N", sort=None, title=None, axis=alt.Axis(labelLimit=320)),
            x=alt.X("ci_low:Q", title="Airport effect on fare per km ($), with 95% confidence interval",
                    axis=alt.Axis(tickCount=6, format="+.2f")),
            x2="ci_high:Q",
        )
        + alt.Chart(plot_models).mark_point(filled=True, size=140, color=AIRPORT).encode(
            y=alt.Y("model:N", sort=None),
            x="airport_effect_per_km:Q",
            tooltip=[alt.Tooltip("model:N", title="Model"),
                     alt.Tooltip("airport_effect_per_km:Q", title="Airport effect", format="+.3f"),
                     alt.Tooltip("p_value:Q", title="p-value", format=".4f"),
                     alt.Tooltip("r_squared:Q", title="R²", format=".3f"),
                     alt.Tooltip("n:Q", title="Trips", format=",")],
        )
        + alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(strokeDash=[4, 4], color="gray").encode(x="x:Q")
    ).properties(height=220),
    width="stretch",
)
st.markdown(
    f"Regression recovers the pricing rule exactly (R² = 1.00): **base fare = ${formula['Intercept']:.2f} "
    f"+ ${formula['distance_km']:.2f}/km + ${formula['duration_mins']:.2f}/min**, times surge, with no "
    f"airport term (p = {load('fare_formula.csv').set_index('term').loc['airport_trip[T.True]', 'p_value']:.2f}). "
    "Dividing by distance gives fare per km = surge × ($2.50 ÷ km + $1.10 + $0.20 × minutes per km), so the "
    "models control for 1/distance and minutes per km. Model 4 explains 99% of the variation and leaves "
    "no airport effect."
)
with st.expander("Model details"):
    st.dataframe(models, hide_index=True, width="stretch")

st.divider()

a, b, c = st.columns(3)
with a:
    st.subheader("Every city, same answer")
    show = cities[["city", "raw_gap", "raw_p_value", "controlled_gap", "controlled_p_value"]].rename(
        columns={"city": "City", "raw_gap": "Raw gap", "raw_p_value": "Raw p",
                 "controlled_gap": "Controlled gap", "controlled_p_value": "Controlled p"})
    pfmt = lambda p: "<0.001" if p < 0.001 else f"{p:.2f}"
    show["Raw p"] = show["Raw p"].map(pfmt)
    show["Controlled p"] = show["Controlled p"].map(pfmt)
    show["Raw gap"] = show["Raw gap"].map(lambda x: f"{x:+.2f}")
    show["Controlled gap"] = show["Controlled gap"].map(lambda x: f"{0.0 if abs(x) < 0.005 else x:+.2f}")
    st.dataframe(show, hide_index=True, width="stretch")
    st.caption("Raw gaps in Chicago, Houston and New York are significant; Los Angeles is not. "
               "After controls the gap is zero in all four.")
with b:
    st.subheader("Per minute and surge")
    st.markdown(
        f"- **Per minute:** airport ${per_min['airport_fare_per_min']:.2f} vs "
        f"${per_min['non_airport_fare_per_min']:.2f} raw, "
        f"**{per_min['gap_controlling_for_trip_length_and_speed']:+.3f}** after controls "
        f"(p = {per_min['controlled_p_value']:.2f}).\n"
        f"- **Surge:** {surge.loc['Airport', 'share_surged']:.1%} of airport trips surge vs "
        f"{surge.loc['Non-airport', 'share_surged']:.1%} of others (chi-square p = "
        f"{surge.loc['Airport', 'chi_square_p_value']:.2f}). Surge does not explain the gap."
    )
with c:
    st.subheader("Do drivers avoid airport trips?")
    st.markdown(
        f"No. Drivers cancel **{cancels.loc['Airport', 'driver_cancel_rate']:.1%}** of airport requests vs "
        f"**{cancels.loc['Non-airport', 'driver_cancel_rate']:.1%}** of others (chi-square p = "
        f"{cancels.loc['Airport', 'p_value']:.3f}). If drivers felt underpaid on airport runs, this is "
        "where it would show up."
    )

st.divider()
st.subheader("The decision")
d1, d2, d3 = st.columns(3)
d1.markdown(
    "**Airport surcharge: no.** "
    f"Matching the non-airport rate would add **${decision['surcharge_needed_per_trip']:.2f}** per airport "
    f"trip ({decision['surcharge_as_pct_of_airport_fare']:.0%} of the average airport fare), about "
    f"**${decision['total_extra_charged_to_riders']:,.0f}** across {int(decision['airport_trips']):,} trips, "
    "to fix a gap the pricing does not create."
)
d2.markdown(
    "**Long-trip pricing change: not on this evidence.** "
    "Lower fare per km on long trips is built into any flat-fee formula and applies to every long trip, "
    "airport or not. Changing it is a separate pricing decision, not an airport fix."
)
d3.markdown(
    "**No change: yes.** "
    "Airport riders pay the same rates as everyone else, surge treats them the same, and drivers take "
    "airport trips at least as readily as other trips."
)
st.caption("Limits: the data has no driver-side costs such as empty return trips from the airport or time "
           "waiting in airport queues. If management worries about driver supply at airports, that is the "
           "next question to test, and it would point to a driver bonus, not a rider surcharge.")

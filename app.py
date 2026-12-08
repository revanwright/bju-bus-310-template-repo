"""BUS 310 RideShare final project: are airport trips underpaid per kilometer?

An editorial-style data story. Reads only the small result files in data/
(built by analysis/run_all.py), plus the fare formula for the interactive explorer.
"""
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

DATA = Path(__file__).resolve().parent / "data"
REPO = "https://github.com/revanwright/bju-bus-310-template-repo"
STORY = "https://revanwright.github.io/bju-bus-310-template-repo/"


def load(name: str) -> pd.DataFrame:
    return pd.read_csv(DATA / name)


by_type = load("fare_per_km_by_trip_type.csv").set_index("trip_type")
ttest = load("central_ttest.csv").iloc[0]
models = load("airport_effect_models.csv")
formula_df = load("fare_formula.csv").set_index("term")
formula = formula_df["coefficient"]
bands = load("fare_per_km_by_distance_band.csv")
cities = load("fare_per_km_by_city.csv")
per_min = load("fare_per_minute.csv").iloc[0]
surge = load("surge_by_trip_type.csv").set_index("trip_type")
cancels = load("driver_cancellations.csv").set_index("trip_type")
decision = load("decision_sizing.csv").iloc[0]
final = models.iloc[-1]

BASE, PER_KM, PER_MIN = formula["Intercept"], formula["distance_km"], formula["duration_mins"]
AIR_KM = by_type.loc["Airport", "mean_fare_per_km"]
OTHER_KM = by_type.loc["Non-airport", "mean_fare_per_km"]
RAW_GAP_PCT = abs(ttest["gap"]) / ttest["non_airport_mean"]

# Palette: warm paper, ink, one blue for airport trips, warm grey for everything else
PAPER, INK, MUTED, RULE = "#F6F1E7", "#1C1A17", "#6E665A", "#DCD2C0"
AIRPORT, OTHER, GOOD = "#1F4E8C", "#A39B8C", "#2F6B4F"
SANS = "IBM Plex Sans"
CHART_FONT = "'IBM Plex Sans', Helvetica, Arial, sans-serif"


def money(x: float, digits: int = 2) -> str:
    x = 0.0 if abs(x) < 0.005 else x
    return f"-${abs(x):.{digits}f}" if x < 0 else f"${x:.{digits}f}"


def pval(p: float) -> str:
    return "p < 0.001" if p < 0.001 else f"p = {p:.2f}"


st.set_page_config(page_title="Airport trips aren't underpaid | BUS 310", page_icon="✈️", layout="centered")

st.markdown(
    f"""
<style>
@import url('https://fonts.googleapis.com/css2?family=Newsreader:ital,opsz,wght@0,6..72,400;0,6..72,500;0,6..72,600;1,6..72,400&family=IBM+Plex+Sans:wght@400;500;600&display=swap');

[data-testid="stHeader"], [data-testid="stToolbar"], footer {{ display: none !important; }}
.stApp {{ background: {PAPER}; }}
.block-container {{ max-width: 780px; padding-top: 3.5rem; padding-bottom: 5rem; }}
html, body, .stApp, .stMarkdown p, .stMarkdown li {{ font-family: 'Newsreader', Georgia, serif; color: {INK}; }}
.stMarkdown p {{ font-size: 1.18rem; line-height: 1.6; }}

.kicker {{ font-family: '{SANS}', sans-serif; font-size: 0.78rem; font-weight: 600; letter-spacing: 0.12em;
          text-transform: uppercase; color: {AIRPORT}; margin-bottom: 0.9rem; }}
.hed {{ font-family: 'Newsreader', serif; font-weight: 500; font-size: 3.4rem; line-height: 1.02;
       letter-spacing: -0.02em; margin: 0 0 1.1rem 0; color: {INK}; }}
.dek {{ font-family: 'Newsreader', serif; font-size: 1.42rem; line-height: 1.45; color: #4A443B; margin: 0 0 1.6rem 0; }}
.byline {{ font-family: '{SANS}', sans-serif; font-size: 0.82rem; color: {MUTED};
          border-top: 1px solid {INK}; border-bottom: 1px solid {RULE}; padding: 0.6rem 0; margin-bottom: 2.4rem; }}
.byline b {{ color: {INK}; font-weight: 600; }}

.stats {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 0; margin: 0 0 3rem 0; }}
.stat {{ padding: 0 1.2rem; border-left: 1px solid {RULE}; }}
.stat:first-child {{ padding-left: 0; border-left: none; }}
.stat .num {{ font-family: 'Newsreader', serif; font-size: 3rem; font-weight: 500; line-height: 1; color: {INK}; }}
.stat .num.blue {{ color: {AIRPORT}; }}
.stat .lbl {{ font-family: '{SANS}', sans-serif; font-size: 0.86rem; line-height: 1.4; color: {MUTED}; margin-top: 0.55rem; }}

.sec {{ margin-top: 3.6rem; padding-top: 1rem; border-top: 1px solid {INK}; }}
.sec-num {{ font-family: '{SANS}', sans-serif; font-size: 0.74rem; font-weight: 600; letter-spacing: 0.12em;
           text-transform: uppercase; color: {MUTED}; }}
.sec h2 {{ font-family: 'Newsreader', serif; font-weight: 500; font-size: 2.1rem; line-height: 1.12;
          letter-spacing: -0.01em; margin: 0.35rem 0 0.9rem 0; color: {INK}; padding: 0; }}

.chart-title {{ font-family: '{SANS}', sans-serif; font-weight: 600; font-size: 1rem; color: {INK}; margin: 1.6rem 0 0.15rem 0; }}
.chart-sub {{ font-family: '{SANS}', sans-serif; font-size: 0.86rem; color: {MUTED}; margin-bottom: 0.4rem; }}
.chart-src {{ font-family: '{SANS}', sans-serif; font-size: 0.74rem; color: {MUTED}; border-top: 1px solid {RULE};
             padding-top: 0.4rem; margin: 0.2rem 0 1.4rem 0; }}
.key {{ display: inline-block; width: 10px; height: 10px; border-radius: 50%; margin: 0 0.3rem 0 0.9rem; vertical-align: 0; }}
.key:first-child {{ margin-left: 0; }}

.formula {{ background: #FBF8F2; border: 1px solid {RULE}; border-left: 4px solid {AIRPORT}; padding: 1.4rem 1.6rem; margin: 1.4rem 0; }}
.formula .eq {{ display: flex; flex-wrap: wrap; align-items: flex-start; gap: 0.2rem 0.55rem; }}
.formula .op {{ font-family: 'Newsreader', serif; font-size: 1.65rem; line-height: 1.2; color: {MUTED}; }}
.formula .term {{ display: flex; flex-direction: column; }}
.formula .term .v {{ font-family: 'Newsreader', serif; font-size: 1.65rem; line-height: 1.2; color: {INK}; white-space: nowrap; }}
.formula .term .t {{ font-family: '{SANS}', sans-serif; font-size: 0.72rem; color: {MUTED}; letter-spacing: 0.08em;
                    text-transform: uppercase; margin-top: 0.1rem; }}
.formula .note {{ font-family: '{SANS}', sans-serif; font-size: 0.86rem; color: {MUTED}; margin-top: 0.9rem; }}

.explorer {{ background: #FBF8F2; border: 1px solid {RULE}; padding: 1.3rem 1.5rem 0.6rem 1.5rem; margin: 1.6rem 0 0.4rem 0; }}
.explorer .label {{ font-family: '{SANS}', sans-serif; font-size: 0.74rem; font-weight: 600; letter-spacing: 0.12em;
                   text-transform: uppercase; color: {AIRPORT}; }}
.explorer .q {{ font-family: 'Newsreader', serif; font-size: 1.4rem; margin: 0.2rem 0 0 0; }}
.readout {{ font-family: '{SANS}', sans-serif; font-size: 0.9rem; color: {MUTED}; }}
.readout .big {{ font-family: 'Newsreader', serif; font-size: 2.6rem; color: {INK}; line-height: 1; display: block; margin: 0.3rem 0; }}

.checks {{ display: grid; grid-template-columns: repeat(3, 1fr); gap: 1rem; margin: 1.2rem 0; }}
.check {{ border-top: 3px solid {INK}; padding-top: 0.7rem; }}
.check .q {{ font-family: '{SANS}', sans-serif; font-size: 0.82rem; font-weight: 600; color: {MUTED}; line-height: 1.35; min-height: 2.3rem; }}
.check .a {{ font-family: 'Newsreader', serif; font-size: 1.7rem; font-weight: 500; margin: 0.35rem 0; color: {INK}; }}
.check .d {{ font-family: '{SANS}', sans-serif; font-size: 0.85rem; line-height: 1.45; color: #4A443B; }}

.opt {{ display: grid; grid-template-columns: 1fr 9.5rem; gap: 1.2rem; padding: 1.1rem 0; border-bottom: 1px solid {RULE}; }}
.opt:first-of-type {{ border-top: 1px solid {INK}; }}
.opt .name {{ font-family: 'Newsreader', serif; font-size: 1.4rem; font-weight: 500; }}
.opt .why {{ font-family: '{SANS}', sans-serif; font-size: 0.9rem; line-height: 1.5; color: #4A443B; margin-top: 0.25rem; }}
.opt .v {{ font-family: '{SANS}', sans-serif; font-size: 0.74rem; font-weight: 600; letter-spacing: 0.1em; text-transform: uppercase;
          text-align: center; padding: 0.45rem 0.4rem; border: 1px solid {MUTED}; color: {MUTED}; align-self: start; }}
.opt.pick {{ background: #EAF0E8; margin: 0 -1rem; padding-left: 1rem; padding-right: 1rem; border-bottom-color: {GOOD}; }}
.opt.pick .v {{ background: {GOOD}; border-color: {GOOD}; color: #fff; }}

.limits {{ background: #EFE8DA; padding: 1.2rem 1.4rem; margin-top: 2.4rem; font-family: '{SANS}', sans-serif; font-size: 0.9rem; line-height: 1.55; color: #3D382F; }}
.limits b {{ color: {INK}; }}
.foot {{ font-family: '{SANS}', sans-serif; font-size: 0.78rem; line-height: 1.6; color: {MUTED}; margin-top: 2rem; border-top: 1px solid {RULE}; padding-top: 0.8rem; }}
.foot a, .byline a {{ color: {AIRPORT}; }}

[data-testid="stSlider"] label p {{ font-family: '{SANS}', sans-serif !important; font-size: 0.85rem !important; color: {MUTED} !important; }}
[data-testid="stExpander"] summary p {{ font-family: '{SANS}', sans-serif !important; font-size: 0.9rem !important; }}
[data-testid="stExpander"] details {{ border-color: {RULE}; background: transparent; }}

@media (max-width: 640px) {{
  .hed {{ font-size: 2.4rem; }}
  .stats, .checks {{ grid-template-columns: 1fr; gap: 1.2rem; }}
  .stat {{ border-left: none; padding-left: 0; }}
  .opt {{ grid-template-columns: 1fr; }}
}}
</style>
""",
    unsafe_allow_html=True,
)


def html(s: str) -> None:
    st.markdown(s, unsafe_allow_html=True)


def section(num: str, title: str) -> None:
    html(f'<div class="sec"><div class="sec-num">{num}</div><h2>{title}</h2></div>')


def chart_head(title: str, sub: str) -> None:
    html(f'<div class="chart-title">{title}</div><div class="chart-sub">{sub}</div>')


def chart_src(text: str) -> None:
    html(f'<div class="chart-src">{text}</div>')


def styled(chart: alt.TopLevelMixin) -> alt.TopLevelMixin:
    return (
        chart.configure(background="transparent", font=CHART_FONT)
        .configure_view(stroke=None)
        .configure_axis(labelFont=CHART_FONT, titleFont=CHART_FONT, labelColor=MUTED, titleColor=MUTED, labelFontSize=12,
                        titleFontSize=12, titleFontWeight=400, domainColor=RULE, tickColor=RULE, gridColor="#E6DDCC")
    )


def show(chart: alt.TopLevelMixin) -> None:
    st.altair_chart(styled(chart), theme=None, width="stretch")


# ---------------------------------------------------------------- Headline
html(
    f"""
<div class="kicker">Rideshare pricing · BUS 310 final project</div>
<div class="hed">Airport trips aren't underpaid. They're just long.</div>
<div class="dek">Airport riders pay {RAW_GAP_PCT:.0%} less per kilometer than everyone else, and a surcharge looks
like the obvious fix. But the gap comes from trip length, not the airport. The right move is no change.</div>
<div class="byline"><b>Evan Wright</b> &nbsp;·&nbsp; December 2026 &nbsp;·&nbsp;
{int(ttest['n_airport'] + ttest['n_non_airport']):,} completed trips in Chicago, Houston, Los Angeles and New York</div>

<div class="stats">
  <div class="stat"><div class="num">{RAW_GAP_PCT:.0%}</div>
    <div class="lbl">less per km on airport trips at first glance ({money(AIR_KM)} vs {money(OTHER_KM)})</div></div>
  <div class="stat"><div class="num blue">{money(final['airport_effect_per_km'])}</div>
    <div class="lbl">gap per km once trips of the same distance and speed are compared ({pval(final['p_value'])})</div></div>
  <div class="stat"><div class="num">{money(decision['surcharge_needed_per_trip'])}</div>
    <div class="lbl">extra per airport trip a surcharge would charge riders to close a gap that isn't real</div></div>
</div>
"""
)

st.link_button("Open the full interactive version: scroll story, live filters and surcharge simulator", STORY,
               type="primary", width="stretch")

# ---------------------------------------------------------------- 1. The gap
section("1 · The gap", "At first glance, airport riders get a discount")
st.markdown(
    f"Across {int(ttest['n_airport']):,} airport trips and {int(ttest['n_non_airport']):,} other trips, "
    f"airport rides bring in {money(abs(ttest['gap']))} less per kilometer. That is not noise: a Welch t-test puts "
    f"it at t = {ttest['t']:.1f}, {pval(ttest['p_value'])}. If the platform were quietly undercharging airport "
    "riders, this is exactly what it would look like."
)
chart_head("Airport trips earn less per kilometer", "Average fare per km, completed trips")
raw = pd.DataFrame({
    "group": ["Airport trips", "All other trips"],
    "value": [AIR_KM, OTHER_KM],
    "kind": ["Airport", "Other"],
})
raw["label"] = raw["value"].map(money)
bars = alt.Chart(raw).encode(
    y=alt.Y("group:N", sort=None, title=None, axis=alt.Axis(domain=False, ticks=False, labelFontSize=13,
                                                            labelColor=INK, labelPadding=10)),
    x=alt.X("value:Q", title=None, axis=None, scale=alt.Scale(domain=[0, 2.9])),
)
show(
    (bars.mark_bar(height=34).encode(color=alt.Color("kind:N", scale=alt.Scale(domain=["Airport", "Other"],
                                                                                range=[AIRPORT, OTHER]), legend=None))
     + bars.mark_text(align="left", dx=8, font=CHART_FONT, fontSize=15, fontWeight=600, color=INK).encode(text="label:N"))
    .properties(height=110)
)
chart_src(f"Source: RideShare database, completed trips. Airport trip = pickup or dropoff in an airport zone.")

# ---------------------------------------------------------------- 2. The formula
section("2 · The rule", "But every trip is priced by the same formula")
st.markdown(
    "Before blaming the airport, it helps to know how fares are actually set. A regression on every completed "
    "trip recovers the pricing rule exactly. There is no airport line in it."
)
html(
    f"""
<div class="formula">
  <div class="eq"><span class="op" style="color:#1C1A17">Fare =</span><span class="op">(</span>
    <span class="term"><span class="v">{money(BASE)}</span><span class="t">flat fee</span></span><span class="op">+</span>
    <span class="term"><span class="v">{money(PER_KM)} × km</span><span class="t">distance</span></span><span class="op">+</span>
    <span class="term"><span class="v">{money(PER_MIN)} × min</span><span class="t">time</span></span><span class="op">)</span>
    <span class="op">×</span><span class="term"><span class="v">surge</span><span class="t">demand</span></span></div>
  <div class="note">Fit on all completed trips: R² = 1.00. Adding an airport term changes nothing
  (coefficient {money(formula['airport_trip[T.True]'])}, {pval(formula_df.loc['airport_trip[T.True]', 'p_value'])}).</div>
</div>
"""
)
st.markdown(
    f"Look at what that flat {money(BASE)} does. On a 5 km trip it adds {money(BASE / 5)} to every kilometer. "
    f"On a 30 km trip it adds only {money(BASE / 30)}. The same thing happens with the per-minute charge: a fast "
    "highway trip piles up fewer minutes per kilometer than a crawl across downtown. **Long, fast trips are "
    "cheaper per kilometer by design, whoever takes them.**"
)

# ---------------------------------------------------------------- 3. Distance
section("3 · The real driver", "Airport trips are the long ones")
avg_air_km, avg_other_km = by_type.loc["Airport", "mean_km"], by_type.loc["Non-airport", "mean_km"]
short = bands[bands["distance_band"] == "Under 15 km"].iloc[0]
st.markdown(
    f"The average airport trip runs {avg_air_km:.1f} km, about twice the {avg_other_km:.1f} km of other trips. "
    f"Not one airport trip is shorter than 15 km, while {int(short['trips']):,} city trips are. Those short trips "
    f"earn {money(short['mean_fare_per_km'])} per km and drag the non-airport average up. Line trips up by "
    "distance and the two groups land close together."
)
chart_head("Fare per km falls as trips get longer, for every kind of trip",
           f'Average fare per km by trip distance &nbsp;<span class="key" style="background:{AIRPORT}"></span>Airport'
           f'<span class="key" style="background:{OTHER}"></span>All other trips')
b = bands.copy()
b["kind"] = b["trip_type"].map({"Airport": "Airport", "Non-airport": "Other"})
order = ["Under 15 km", "15-20 km", "20-30 km", "30-40 km", "40+ km"]
b["label"] = b["mean_fare_per_km"].map(money)
XS = alt.Scale(domain=order)
YS = alt.Scale(domain=[1.5, 2.8])
x = alt.X("distance_band:N", scale=XS, title=None,
          axis=alt.Axis(labelAngle=0, labelFontSize=12, labelColor=INK, domain=False, ticks=False, labelPadding=8))
y = alt.Y("mean_fare_per_km:Q", title=None, scale=YS,
          axis=alt.Axis(format="$.2f", tickCount=5, domain=False, ticks=False, labelPadding=6))
color = alt.Color("kind:N", scale=alt.Scale(domain=["Airport", "Other"], range=[AIRPORT, OTHER]), legend=None)
shade = alt.Chart(pd.DataFrame({"d": ["Under 15 km"], "lo": [1.5], "hi": [2.8]})).mark_rect(
    color="#ECE4D4", opacity=0.8).encode(x=alt.X("d:N", scale=XS), y=alt.Y("lo:Q", scale=YS), y2="hi:Q")
shade_note = alt.Chart(pd.DataFrame({"d": ["Under 15 km"], "v": [1.58], "t": ["No airport trips"]})).mark_text(
    font=CHART_FONT, fontSize=11, color=MUTED, fontStyle="italic").encode(x=alt.X("d:N", scale=XS), y=alt.Y("v:Q", scale=YS), text="t:N")
lines = alt.Chart(b).mark_line(strokeWidth=2.5).encode(x=x, y=y, color=color, detail="kind:N")
dots = alt.Chart(b).mark_circle(size=90, opacity=1).encode(
    x=x, y=y, color=color,
    tooltip=[alt.Tooltip("trip_type:N", title="Trips"), alt.Tooltip("distance_band:N", title="Distance"),
             alt.Tooltip("trips:Q", title="Count", format=","),
             alt.Tooltip("mean_fare_per_km:Q", title="Fare per km", format="$.2f"),
             alt.Tooltip("mean_min_per_km:Q", title="Minutes per km", format=".2f")])
end = b[b["distance_band"].isin(["Under 15 km", "40+ km"])].copy()
end["dy"] = end["kind"].map({"Airport": 16, "Other": -14})
labels_air = alt.Chart(end[end["kind"] == "Airport"]).mark_text(font=CHART_FONT, fontSize=12, fontWeight=600, dy=18).encode(
    x=x, y=y, text="label:N", color=color)
labels_oth = alt.Chart(end[end["kind"] == "Other"]).mark_text(font=CHART_FONT, fontSize=12, fontWeight=600, dy=-15).encode(
    x=x, y=y, text="label:N", color=color)
show((shade + shade_note + lines + dots + labels_air + labels_oth).properties(height=320))
far_air = bands[(bands["distance_band"] == "40+ km") & (bands["trip_type"] == "Airport")].iloc[0]
far_oth = bands[(bands["distance_band"] == "40+ km") & (bands["trip_type"] == "Non-airport")].iloc[0]
chart_src(
    f"Where airport trips still dip lower, as on the longest runs, it is speed: airport trips over 40 km take "
    f"{far_air['mean_min_per_km']:.1f} minutes per km vs {far_oth['mean_min_per_km']:.1f} for other long trips, "
    "so they collect less of the per-minute charge. Hover for trip counts."
)

# Interactive explorer
html(
    """<div class="explorer"><div class="label">Try it</div>
<div class="q">Same formula, different trip. What does each kilometer earn?</div></div>"""
)
c1, c2 = st.columns(2)
with c1:
    km = st.slider("Trip distance (km)", 2, 60, 26, step=1)
with c2:
    kmh = st.slider("Average speed (km/h)", 15, 75, 35, step=5)
mins = km / kmh * 60
fare = BASE + PER_KM * km + PER_MIN * mins
parts = pd.DataFrame({
    "part": ["Flat fee", "Distance", "Time"],
    "value": [BASE / km, PER_KM, PER_MIN * mins / km],
})
parts["label"] = parts["value"].map(money)
parts["o"] = [0, 1, 2]
r1, r2 = st.columns([1, 2])
with r1:
    html(
        f'<div class="readout">Fare before surge<span class="big">{money(fare)}</span>'
        f'{mins:.0f} minutes &nbsp;·&nbsp; <b style="color:{AIRPORT}">{money(fare / km)} per km</b></div>'
    )
with r2:
    stack = alt.Chart(parts).encode(
        x=alt.X("value:Q", stack="zero", title=None, scale=alt.Scale(domain=[0, 3.2]),
                axis=alt.Axis(format="$.2f", values=[0, 1, 2, 3], domain=False, ticks=False, grid=False)),
        order=alt.Order("o:Q"),
    )
    show(
        (stack.mark_bar(height=34).encode(
            color=alt.Color("part:N", scale=alt.Scale(domain=["Flat fee", "Distance", "Time"],
                                                       range=["#C9B99A", AIRPORT, "#7FA0C7"]),
                            legend=alt.Legend(orient="top", title=None, labelFont=CHART_FONT, labelColor=MUTED,
                                              symbolType="square", labelFontSize=12)),
            tooltip=[alt.Tooltip("part:N", title="Part"), alt.Tooltip("value:Q", title="Per km", format="$.2f")]))
        .properties(height=90, title=alt.TitleParams("What one kilometer is made of", font=CHART_FONT, fontSize=12,
                                                       fontWeight=400, color=MUTED, anchor="start"))
    )
city_trip = (BASE + PER_KM * 5 + PER_MIN * 5 / 20 * 60) / 5
airport_trip = (BASE + PER_KM * 30 + PER_MIN * 30 / 50 * 60) / 30
chart_src(
    f"For reference: a 5 km downtown trip at 20 km/h earns {money(city_trip)} per km. A 30 km airport run at "
    f"50 km/h earns {money(airport_trip)}. Nobody gave the airport rider a discount."
)

# ---------------------------------------------------------------- 4. Like with like
section("4 · The test", "Compare like with like and the gap disappears")
st.markdown(
    "To test it properly, I compared trips with the same distance, the same speed, the same surge and the same "
    f"city, using only the 15 km and up range where airport trips exist. The airport gap drops from "
    f"{money(ttest['gap'])} to {money(final['airport_effect_per_km'])} per km ({pval(final['p_value'])}). "
    "It holds in every city."
)
chart_head("In every city, the gap goes to zero once trips are comparable",
           f'Airport gap in fare per km &nbsp;<span class="key" style="background:transparent;border:2px solid {OTHER};'
           f'width:11px;height:11px"></span>Raw<span class="key" style="background:{AIRPORT}"></span>'
           'Same distance, speed, surge and city')
rows = [("All four cities", ttest["gap"], final["airport_effect_per_km"], ttest["p_value"])]
rows += [(r.city, r.raw_gap, r.controlled_gap, r.raw_p_value) for r in cities.itertuples()]
d = pd.DataFrame(rows, columns=["city", "raw", "controlled", "raw_p"])
d["raw_label"] = d.apply(lambda r: money(r.raw) + ("" if r.raw_p < 0.05 else " (not significant)"), axis=1)
d["ctrl_label"] = d["controlled"].map(money)
city_order = list(d["city"])
yc = alt.Y("city:N", sort=city_order, title=None,
           axis=alt.Axis(domain=False, ticks=False, labelFontSize=13, labelColor=INK, labelPadding=10, grid=False))
xs = alt.Scale(domain=[-1.05, 0.25])
xc = alt.Axis(format="$.2f", values=[-1, -0.75, -0.5, -0.25, 0], domain=False, ticks=False, title=None)
zero = alt.Chart(pd.DataFrame({"x": [0]})).mark_rule(color=INK, strokeWidth=1).encode(x=alt.X("x:Q", scale=xs, axis=xc))
zero_lbl = alt.Chart(pd.DataFrame({"x": [0], "city": ["All four cities"], "t": ["No gap"]})).mark_text(
    font=CHART_FONT, fontSize=11, color=INK, dy=-24, align="left", dx=6).encode(x=alt.X("x:Q", scale=xs), y=yc, text="t:N")
link = alt.Chart(d).mark_rule(color="#C9BFAE", strokeWidth=2).encode(
    y=yc, x=alt.X("raw:Q", scale=xs, axis=xc), x2="controlled:Q")
raw_pt = alt.Chart(d).mark_point(shape="circle", size=130, filled=False, color=OTHER, strokeWidth=2.5, opacity=1).encode(
    y=yc, x=alt.X("raw:Q", scale=xs),
    tooltip=[alt.Tooltip("city:N", title="City"), alt.Tooltip("raw:Q", title="Raw gap", format="+.3f")])
raw_lbl = alt.Chart(d).mark_text(font=CHART_FONT, fontSize=11, color=MUTED, dy=-15).encode(
    y=yc, x=alt.X("raw:Q", scale=xs), text="raw_label:N")
ctrl_pt = alt.Chart(d).mark_circle(size=150, color=AIRPORT, opacity=1).encode(
    y=yc, x=alt.X("controlled:Q", scale=xs),
    tooltip=[alt.Tooltip("city:N", title="City"), alt.Tooltip("controlled:Q", title="Controlled gap", format="+.4f")])
show((zero + link + raw_pt + raw_lbl + ctrl_pt + zero_lbl).properties(height=300))
chart_src(
    "Controls match the pricing formula: 1 ÷ distance (the flat fee's share), minutes per km, surge and city. "
    "Ordinary least squares with robust standard errors."
)
with st.expander("See the four models step by step"):
    m = models.rename(columns={"model": "Model", "airport_effect_per_km": "Airport gap per km", "p_value": "p",
                               "r_squared": "R²", "n": "Trips"})
    m["95% interval"] = models.apply(lambda r: f"{money(r.ci_low, 3)} to {money(r.ci_high, 3)}", axis=1)
    m["Airport gap per km"] = m["Airport gap per km"].map(lambda v: money(v, 3))
    m["p"] = m["p"].map(lambda v: "<0.001" if v < 0.001 else f"{v:.2f}")
    m["R²"] = m["R²"].map(lambda v: f"{v:.2f}")
    m["Trips"] = m["Trips"].map(lambda v: f"{v:,}")
    st.dataframe(m[["Model", "Airport gap per km", "95% interval", "p", "R²", "Trips"]], hide_index=True,
                 width="stretch")
    st.caption("Models 2 and 3 show a small positive gap because they control distance but not speed. "
               "Long airport runs are faster than other long trips, so once minutes per km is added (model 4), "
               "nothing is left.")

# ---------------------------------------------------------------- 5. Other checks
section("5 · The checks", "Three other places the gap could hide. It doesn't.")
air_surge, oth_surge = surge.loc["Airport", "share_surged"], surge.loc["Non-airport", "share_surged"]
air_c, oth_c = cancels.loc["Airport", "driver_cancel_rate"], cancels.loc["Non-airport", "driver_cancel_rate"]
html(
    f"""
<div class="checks">
  <div class="check"><div class="q">Do airport trips earn less per minute?</div><div class="a">No</div>
    <div class="d">{money(per_min['airport_fare_per_min'])} vs {money(per_min['non_airport_fare_per_min'])} raw,
    but a gap of {abs(per_min['gap_controlling_for_trip_length_and_speed']) * 100:.1f}¢ per minute once length and speed match
    ({pval(per_min['controlled_p_value'])}).</div></div>
  <div class="check"><div class="q">Does surge pricing treat them differently?</div><div class="a">No</div>
    <div class="d">{air_surge:.1%} of airport trips surge vs {oth_surge:.1%} of others
    (chi-square, {pval(surge.loc['Airport', 'chi_square_p_value'])}).</div></div>
  <div class="check"><div class="q">Do drivers avoid airport trips?</div><div class="a">No, the opposite</div>
    <div class="d">Drivers cancel {air_c:.1%} of airport requests vs {oth_c:.1%} of others
    (chi-square, {pval(cancels.loc['Airport', 'p_value'])}). Underpaid trips would get cancelled more, not less.</div></div>
</div>
"""
)

# ---------------------------------------------------------------- 6. Decision
section("6 · The decision", "Recommendation: leave airport pricing alone")
html(
    f"""
<div class="opt"><div><div class="name">Add an airport surcharge</div>
  <div class="why">Closing the raw gap would take {money(decision['surcharge_needed_per_trip'])} more per airport trip,
  {decision['surcharge_as_pct_of_airport_fare']:.0%} of the average airport fare, or about
  ${decision['total_extra_charged_to_riders']:,.0f} across {int(decision['airport_trips']):,} trips. It would fix a
  gap the pricing never created.</div></div><div class="v">No</div></div>
<div class="opt"><div><div class="name">Change long-trip pricing</div>
  <div class="why">Lower fare per km on long trips is built into any flat-fee formula and applies to every long trip,
  airport or not. That is a separate pricing decision, not an airport problem.</div></div>
  <div class="v">Not on this evidence</div></div>
<div class="opt pick"><div><div class="name">Make no change</div>
  <div class="why">Airport riders pay the same rates as everyone else, surge treats them the same, and drivers take
  airport trips at least as readily as any other.</div></div><div class="v">Recommended</div></div>

<div class="limits"><b>What this can't tell us.</b> The database has no driver-side costs, like driving back empty
from the airport or waiting in the airport queue. If drivers start avoiding airport runs, that is the next question to
test, and the answer would be a driver bonus, not a rider surcharge.</div>

<div class="foot">Data: BUS 310 RideShare SQLite database (read-only), completed trips only, n =
{int(ttest['n_airport'] + ttest['n_non_airport']):,}. Methods: Welch t-test, OLS regression with robust standard
errors, chi-square tests. Every query and script is in the <a href="{REPO}" target="_blank">project repository</a>,
along with the <a href="{REPO}/blob/main/AI_DISCLOSURE.md" target="_blank">AI use disclosure</a>.</div>
"""
)

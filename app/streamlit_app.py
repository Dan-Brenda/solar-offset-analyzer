"""The public app. It runs the model on the modeled sample home.

Run from the repo folder:
    .\\.venv\\Scripts\\python.exe -m streamlit run app\\streamlit_app.py
"""

import sys
from pathlib import Path

import altair as alt
import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from offset.sample import (  # noqa: E402
    OLD_RATE,
    SAMPLE,
    SOLAR_RATE,
    bills_without_solar,
    quick_guess,
    read_sample,
    run_sample,
)

REPO = "https://github.com/Dan-Brenda/solar-offset-analyzer"
BLUE, ORANGE, GRAY, INK = "#257de0", "#eb6834", "#a3a3a3", "#191919"
MONTHS = "Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split()
SIZE_LIMIT_FORM = 1.0  # Above 100% of yearly use, SDG&E asks for a signed form.


@st.cache_data
def load():
    return read_sample()


@st.cache_data
def before():
    return bills_without_solar(load())


@st.cache_data(show_spinner="Working through 8,760 hours...")
def run(size_kw, battery):
    return run_sample(load(), size_kw, battery)


@st.cache_data
def read_table(name):
    return pd.read_csv(SAMPLE / name)


def clock(hour):
    return f"{(hour - 1) % 12 + 1} {'am' if hour < 12 else 'pm'}"


def dollars(amount):
    return f"\\${amount:,.0f}"  # The backslash stops Streamlit reading $ as math.


def color_scale(names, colors):
    return alt.Scale(domain=names, range=colors)


def monthly_chart(old, new, name, color):
    table = pd.concat(
        [
            pd.DataFrame({"month": old["month"], "Bill": old["total"], "Case": "Before solar"}),
            pd.DataFrame({"month": new["month"], "Bill": new["total"], "Case": name}),
        ]
    )
    table["Month"] = table["month"].map(lambda m: MONTHS[m - 1])
    order = ["Before solar", name]
    return (
        alt.Chart(table)
        .mark_bar(cornerRadiusTopLeft=3, cornerRadiusTopRight=3)
        .encode(
            x=alt.X("Month:N", sort=MONTHS, title=None, axis=alt.Axis(labelAngle=0)),
            xOffset=alt.XOffset("Case:N", sort=order),
            y=alt.Y("Bill:Q", title="Monthly bill", axis=alt.Axis(format="$,.0f")),
            color=alt.Color(
                "Case:N", scale=color_scale(order, [GRAY, color]),
                legend=alt.Legend(title=None, orient="top"),
            ),
            tooltip=["Month", "Case", alt.Tooltip("Bill:Q", format="$,.2f")],
        )
        .properties(height=320)
    )


def day_chart(flows, month, battery):
    """An average day: where the home's power comes from, and the solar made."""
    hours = flows[flows["timestamp_local"].dt.month == month]
    names = {"self_used": "From solar", "discharged": "From the battery", "imported": "Bought"}
    colors = {"self_used": BLUE, "discharged": ORANGE, "imported": GRAY}
    if not battery:
        del names["discharged"]
    day = hours.groupby(hours["timestamp_local"].dt.hour)[[*names, "kwh_produced"]].mean()
    day.index.name = "hour"
    day = day.reset_index()
    day["Time"] = day["hour"].map(clock)
    day["middle"] = day["hour"] + 0.5
    long = day.melt(["Time", "hour"], list(names), "part", "kWh")
    long["end"] = long["hour"] + 0.9
    long["Source"] = long["part"].map(names)
    # Stack the parts on top of each other: solar, then battery, then bought.
    long["top"] = long.groupby("hour")["kWh"].cumsum()
    long["bottom"] = long["top"] - long["kWh"]

    # Hours are numbers here, so the chart always keeps them in time order.
    label = "datum.value % 24 == 0 ? '12 am' : datum.value == 12 ? '12 pm' : "
    label += "datum.value < 12 ? datum.value + ' am' : (datum.value - 12) + ' pm'"
    axis = alt.Axis(values=list(range(0, 25, 4)), labelExpr=label, grid=False)
    scale = alt.Scale(domain=[0, 24], nice=False)
    evening = pd.DataFrame({"start": [16], "end": [21]})
    band = (
        alt.Chart(evening)
        .mark_rect(color="#f3ead8", opacity=0.7)
        .encode(x=alt.X("start:Q", scale=scale, axis=axis, title=None), x2="end:Q")
    )
    bars = (
        alt.Chart(long)
        .mark_bar()
        .encode(
            x=alt.X("hour:Q", scale=scale, axis=axis, title=None),
            x2="end:Q",
            y=alt.Y("bottom:Q", title="kWh in the hour"),
            y2="top:Q",
            color=alt.Color(
                "Source:N",
                scale=color_scale(list(names.values()), [colors[part] for part in names]),
                legend=alt.Legend(title="Home's power", orient="top"),
            ),
            tooltip=["Time", "Source", alt.Tooltip("kWh:Q", format=".2f")],
        )
    )
    line = (
        alt.Chart(day)
        .mark_line(color=INK, strokeWidth=2, strokeDash=[5, 3])
        .encode(
            x=alt.X("middle:Q", scale=scale, axis=axis, title=None),
            y="kwh_produced:Q",
            tooltip=["Time", alt.Tooltip("kwh_produced:Q", title="Solar made", format=".2f")],
        )
    )
    return (band + bars + line).properties(height=340)


def size_chart(sizes, size_kw, battery):
    names = ["Solar only", "Solar with a battery"]
    table = sizes.assign(
        Case=sizes["battery"].map({False: names[0], True: names[1]})
    )
    base = alt.Chart(table).encode(
        x=alt.X("size_kw:Q", title="System size in kW", scale=alt.Scale(domain=[1, 8]),
                axis=alt.Axis(tickMinStep=1, grid=False)),
        y=alt.Y("last_kw_saves:Q", title="Saved by the last kW", axis=alt.Axis(format="$,.0f")),
        color=alt.Color("Case:N", scale=color_scale(names, [BLUE, ORANGE]),
                        legend=alt.Legend(title=None, orient="top")),
        tooltip=[
            alt.Tooltip("size_kw:Q", title="Size (kW)"), "Case",
            alt.Tooltip("last_kw_saves:Q", title="Last kW saves", format="$,.0f"),
            alt.Tooltip("saves:Q", title="Total from solar", format="$,.0f"),
        ],
    )
    chosen = alt.Chart(pd.DataFrame({"size": [size_kw]})).mark_rule(
        color=INK, strokeDash=[4, 4]
    ).encode(x="size:Q")
    return (base.mark_line(strokeWidth=2) + base.mark_point(filled=True, size=70) + chosen).properties(
        height=320
    )


def homes_chart(homes):
    limit = alt.Scale(domain=[0, 5000])
    money = alt.Axis(format="$,.0f")
    dots = (
        alt.Chart(homes)
        .mark_circle(size=60, color=BLUE, opacity=0.7)
        .encode(
            x=alt.X("model_total:Q", title="Hour-by-hour answer", scale=limit, axis=money),
            y=alt.Y("shortcut:Q", title="Quick guess", scale=limit, axis=money),
            tooltip=[
                alt.Tooltip("kwh_used:Q", title="Yearly use (kWh)", format=",.0f"),
                alt.Tooltip("model_total:Q", title="Hour by hour", format="$,.0f"),
                alt.Tooltip("shortcut:Q", title="Quick guess", format="$,.0f"),
            ],
        )
    )
    ends = pd.DataFrame({"model_total": [0, 5000], "shortcut": [0, 5000]})
    line = alt.Chart(ends).mark_line(color=GRAY, strokeWidth=2).encode(
        x="model_total:Q", y="shortcut:Q"
    )
    return (line + dots).properties(height=420)


st.set_page_config(page_title="Solar Offset Analyzer", page_icon="☀️", layout="centered")
st.title("Solar Offset Analyzer")
st.markdown(
    "Most solar calculators guess from your average bill. This one rebuilds the bill "
    "**hour by hour** and shows how far off that guess is."
)
st.caption(
    "One modeled home in San Diego on SDG&E's 2026 prices. It is not a real household, and it "
    "is not advice. This page does not recommend buying solar, a battery or any product."
)

left, right = st.columns([2, 1], vertical_alignment="center")
size_kw = left.slider("Solar system size (kW)", 1.0, 8.0, 5.0, 0.5, format="%.1f")
battery = right.toggle("Add a 13.5 kWh battery")

flows, bills = run(size_kw, battery)
old = before()
old_rate = old[old["rate"] == OLD_RATE]
bill_before = old_rate["total"].sum()
bill_switched = old.loc[old["rate"] == SOLAR_RATE, "total"].sum()
bill_after = bills["total"].sum()
saves = bill_before - bill_after
made, used = flows["kwh_produced"].sum(), flows["kwh_used"].sum()
exported, imported = flows["exported"].sum(), flows["imported"].sum()

one, two, three = st.columns(3)
one.metric("Yearly bill before", f"${bill_before:,.0f}")
two.metric("Yearly bill after", f"${bill_after:,.0f}")
three.metric("Drop in the bill", f"${saves:,.0f}")

rate_switch = bill_before - bill_switched
if battery:
    solar_only = run(size_kw, False)[1]["total"].sum()
    st.markdown(
        f"Of that, {dollars(rate_switch)} comes from moving to SDG&E's required solar rate, "
        f"{dollars(bill_switched - solar_only)} from the solar and "
        f"{dollars(solar_only - bill_after)} from the battery. "
        "The cost of the system is not included."
    )
    adds = read_table("app_homes.csv")["battery_adds"]
    st.caption(
        f"This home gets more from a battery than most. With 5 kW of solar, the same battery saves "
        f"{len(adds)} modeled homes {dollars(adds.min())} to {dollars(adds.max())} a year. "
        f"The middle home saves {dollars(adds.median())}."
    )
else:
    guess = quick_guess(load(), bill_before, made)
    gap = guess - saves
    st.markdown(
        f"Of that, {dollars(rate_switch)} comes from moving to SDG&E's required solar rate and "
        f"{dollars(bill_switched - bill_after)} from the solar. The quick guess for this home is "
        f"**{dollars(guess)}**, which is {dollars(abs(gap))} too {'high' if gap > 0 else 'low'}. "
        "The cost of the system is not included."
    )

notes = []
if made > SIZE_LIMIT_FORM * used:
    notes.append(
        "This system makes more in a year than the home uses. SDG&E allows that only if the "
        "owner signs a form saying use will grow."
    )
if exported > imported:
    notes.append(
        "The home sends out more than it buys here. SDG&E would take back some credits at the "
        "end of the year and pay a different rate. This model leaves that out."
    )
if notes:
    st.info(" ".join(notes))

st.header("The bill, month by month")
name, color = ("Solar with a battery", ORANGE) if battery else ("With solar", BLUE)
st.altair_chart(monthly_chart(old_rate, bills, name, color), width="stretch")

st.header("An average day")
month = st.selectbox("Month", range(1, 13), index=6, format_func=lambda m: MONTHS[m - 1])
st.altair_chart(day_chart(flows, month, battery), width="stretch")
st.markdown(
    "The dashed line is the solar made. Where it rises above the bars, the extra goes "
    + ("to the battery or out to the grid. " if battery else "out to the grid for a few cents. ")
    + "The shaded hours, 4 to 9 p.m., are when power costs the most. "
    f"Over the year, this home sends out {exported / made:.0%} of its solar."
)

st.header("What each added kW saves")
st.altair_chart(size_chart(read_table("app_sizes.csv"), size_kw, battery), width="stretch")
st.markdown(
    "Without a battery, each added kW saves less than the one before. The home uses nearly all "
    "of the first kW itself, but most of the later power is sent out. The dashed line marks the "
    "size picked above."
)

st.header("Why not just use the quick guess?")
homes = read_table("app_homes.csv")
close = ((homes["shortcut"] / homes["model_total"] - 1).abs() <= 0.10).mean()
st.markdown(
    f"Each dot is one of {len(homes)} modeled San Diego homes, all with the same 5 kW system and no "
    f"battery. The quick guess gives every home about {dollars(homes['shortcut'].median())}. The "
    f"hour-by-hour answers run from {dollars(homes['model_total'].min())} to "
    f"{dollars(homes['model_total'].max())}. The guess lands within 10% for **{close:.0%}** of them."
)
st.altair_chart(homes_chart(homes), width="stretch")
st.markdown(
    "If the guess were right, the dots would follow the line. It misses because it uses the bill "
    "only to get an average price, so how much power the home uses drops out."
)

with st.expander("How it works, and what it leaves out"):
    st.markdown(
        f"""
- **Every hour:** solar runs the home first. Extra solar goes to the battery, then the grid. The home buys whatever is still missing.
- **Every month:** the model adds up the charges at SDG&E's prices, then takes off export credits by SDG&E's net billing rules.
- **The battery:** it charges only from extra solar, runs the home from 4 to 9 p.m., and loses 11% along the way. The sample home gets more from a battery than most of the {len(homes)} homes do.
- **Checked:** one month's bill without solar matches a hand calculation in Excel to the cent. That shows the code follows our reading of the tariff. It has not been checked against a real bill.
- **Left out:** the cost of solar or a battery, tax credits, the California Climate Credit, battery wear and outages.
"""
    )

st.divider()
st.caption(
    f"[Code]({REPO}) · [Plain-English guide]({REPO}/blob/main/docs/explained.md) · "
    f"[All seven answers]({REPO}/blob/main/docs/findings.md) · Built by Daniel Brenda. "
    "Home data comes from the ResStock™ dataset, NREL and U.S. DOE, CC BY 4.0, moved to 2026 and "
    "added up by hour. Solar data comes from PVWatts. Not advice."
)

import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import numpy as np

from dashboard_data import load_dashboard_data


# Page configuration
st.set_page_config(
    page_title="GridLens",
    page_icon="⚡",

    layout="wide"
)


# Load dashboard data
kpi, full = load_dashboard_data()


# Dashboard title
st.title("GridLens ⚡")
st.subheader("UK Electricity Generation & Carbon Intensity")

st.markdown(
    """
    Explore how electricity generation patterns influence
    the carbon intensity of the Great Britain electricity system.

    This dashboard analyses generation mix, renewable penetration,
    gas dependency and carbon intensity across the selected period.
    """
)

st.caption("Data period: January – June 2026")


# Calculate headline metrics
average_carbon = kpi["Avg_Actual"].mean()
average_renewables = kpi["RENEWABLE_SHARE"].mean()
average_gas = kpi["GAS_DEPENDENCY"].mean()
total_generation = full["GENERATION"].sum() / 1000


# Display headline metrics
col1, col2, col3, col4 = st.columns(4)


col1.metric(
    "Avg. Carbon (gCO₂/kWh)",
    f"{average_carbon:.1f}",
    help="Average daily carbon intensity across the selected dataset period."
)

col2.metric(
    "Renewables (%)",
    f"{average_renewables:.1f}%",
    help="Average daily share of electricity generation supplied by renewable sources."
)

col3.metric(
    "Gas Dependency (%)",
    f"{average_gas:.1f}%",
    help="Average daily share of electricity generation supplied by gas."
)

col4.metric(
    "Generation (GWh)",
    f"{total_generation:,.0f}",
    help="Total electricity generation across the complete dataset period, expressed in GWh."
)


# Generation mix section
st.divider()
st.header("01 -- Electricity Generation Mix")

# Date selection
available_dates = full["DATE"].dt.date.tolist()

selected_date = st.select_slider(
    "Select date",
    options=available_dates,
    value=available_dates[-1],
    format_func=lambda date: date.strftime("%d %B %Y")
)

# Retrieve the selected day's data
selected_day = full.loc[
    full["DATE"].dt.date == selected_date
].iloc[0]


# Daily system overview

st.subheader("Daily System Overview")

col1, col2, col3, col4 = st.columns(4)

col1.metric(
    "Carbon Intensity",
    f"{selected_day['Avg_Actual']:.1f}",
    help="Average carbon intensity for the selected day (gCO₂/kWh)."
)

col2.metric(
    "Renewables",
    f"{selected_day['RENEWABLE_SHARE']:.1f}%",
    help="Percentage of electricity generation supplied by renewables."
)

col3.metric(
    "Gas Dependency",
    f"{selected_day['GAS_DEPENDENCY']:.1f}%",
    help="Percentage of electricity generation supplied by gas."
)

col4.metric(
    "Generation",
    f"{selected_day['GENERATION'] / 1000:,.1f} GWh",
    help="Total electricity generation for the selected day."
)

# Prepare generation mix data
generation_mix = {
    "Gas": selected_day["GAS"],
    "Coal": selected_day["COAL"],
    "Nuclear": selected_day["NUCLEAR"],
    "Wind": selected_day["WIND"] + selected_day["WIND_EMB"],
    "Solar": selected_day["SOLAR"],
    "Hydro": selected_day["HYDRO"],
    "Biomass": selected_day["BIOMASS"],
    "Other": selected_day["OTHER"],
    "Storage": selected_day["STORAGE"],
    "Imports": selected_day["IMPORTS"]
}

# Convert to DataFrame and MWh to GWh
mix_df = pd.DataFrame(
    list(generation_mix.items()),
    columns=["Fuel", "Generation (GWh)"]
)

mix_df["Generation (GWh)"] = mix_df["Generation (GWh)"] / 1000

# Define fixed generation source order
fuel_order = [
    "Nuclear",
    "Wind",
    "Solar",
    "Hydro",
    "Biomass",
    "Gas",
    "Coal",
    "Storage",
    "Imports",
    "Other"
]

# Maintain consistent bar order
mix_df["Fuel"] = pd.Categorical(
    mix_df["Fuel"],
    categories=fuel_order,
    ordered=True
)

mix_df = mix_df.sort_values("Fuel")

# Display generation mix chart
st.subheader(f"Generation by Source – {selected_date}")

# Define colours for each generation source
fuel_colours = {
    "Gas": "#4472C4",
    "Coal": "#555555",
    "Nuclear": "#E6B422",
    "Wind": "#2E8B57",
    "Solar": "#F4C542",
    "Hydro": "#36A6C8",
    "Biomass": "#8B6BB1",
    "Other": "#999999",
    "Storage": "#D17A36",
    "Imports": "#CC6677"
}

# Assign colours based on fuel type
bar_colours = [
    fuel_colours[fuel] for fuel in mix_df["Fuel"]
]

# Create chart
fig, ax = plt.subplots(figsize=(11, 5))

ax.bar(
    mix_df["Fuel"],
    mix_df["Generation (GWh)"],
    color=bar_colours
)

ax.set_ylabel("Generation (GWh)")
ax.set_xlabel("Generation Source")
ax.set_title(f"Electricity Generation Mix – {selected_date}")

ax.grid(axis="y", alpha=0.25)
ax.set_axisbelow(True)

fig.tight_layout()
st.pyplot(fig)

plt.close(fig)

# Historical trends section
st.divider()
st.header("02 -- Historical Trends")

# Date range selection
min_date = full["DATE"].min().date()
max_date = full["DATE"].max().date()

selected_range = st.date_input(
    "Select date range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

start_date, end_date = selected_range

# Filter dataset
filtered_df = full[
    (full["DATE"].dt.date >= start_date) &
    (full["DATE"].dt.date <= end_date)
].copy()

if len(filtered_df) < 3:
    st.warning(
        "Please select a date range containing at least "
        "three days to display meaningful statistical analysis."
    )
    st.stop()

# Carbon intensity trend
st.subheader("Carbon Intensity")

fig, ax = plt.subplots(figsize=(12, 4))

ax.plot(
    filtered_df["DATE"],
    filtered_df["Avg_Actual"],
    color="#555555",
    linewidth=1.5
)

ax.set_ylabel("Carbon Intensity (gCO₂/kWh)")
ax.set_xlabel("Date")
ax.grid(alpha=0.25)
ax.set_axisbelow(True)

fig.tight_layout()
st.pyplot(fig)
plt.close(fig)

# Renewable share and gas dependency

col1, col2 = st.columns(2)

with col1:
    st.subheader("Renewable Share")

    fig, ax = plt.subplots(figsize=(7, 4))

    ax.plot(
        filtered_df["DATE"],
        filtered_df["RENEWABLE_SHARE"],
        color="#2E8B57",
        linewidth=1.5
    )

    ax.set_ylabel("Renewable Share (%)")
    ax.set_xlabel("Date")
    ax.grid(alpha=0.25)
    ax.set_axisbelow(True)

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)

with col2:
    st.subheader("Gas Dependency")

    fig, ax = plt.subplots(figsize=(7, 4))

    ax.plot(
        filtered_df["DATE"],
        filtered_df["GAS_DEPENDENCY"],
        color="#4472C4",
        linewidth=1.5
    )

    ax.set_ylabel("Gas Dependency (%)")
    ax.set_xlabel("Date")
    ax.grid(alpha=0.25)
    ax.set_axisbelow(True)

    fig.tight_layout()
    st.pyplot(fig)
    plt.close(fig)



st.divider()
st.subheader("03 -- Generation Mix & Carbon Intensity")


# Combined generation and carbon intensity trends

fig, ax1 = plt.subplots(figsize=(12, 5.5))

# Renewable share
line1 = ax1.plot(
    filtered_df["DATE"],
    filtered_df["RENEWABLE_SHARE"],
    label="Renewable Share",
    color="#2E8B57",
    linewidth=1.2
)

# Gas dependency
line2 = ax1.plot(
    filtered_df["DATE"],
    filtered_df["GAS_DEPENDENCY"],
    label="Gas Dependency",
    color="#4472C4",
    linewidth=1.2
)

ax1.set_ylabel("Generation Share (%)")
ax1.set_xlabel("Date")
ax1.grid(axis="y", alpha=0.2)
ax1.set_axisbelow(True)

# Show one date tick per month
ax1.xaxis.set_major_locator(mdates.MonthLocator())
ax1.xaxis.set_major_formatter(mdates.DateFormatter("%b"))

# Carbon intensity on secondary axis
ax2 = ax1.twinx()

line3 = ax2.plot(
    filtered_df["DATE"],
    filtered_df["Avg_Actual"],
    label="Carbon Intensity",
    color="#CC6677",
    linewidth=1.2
)

ax2.set_ylabel("Carbon Intensity (gCO₂/kWh)")
ax2.set_ylim(bottom=0)

# Combined legend, positioned above the plotting area
lines = line1 + line2 + line3
labels = [line.get_label() for line in lines]

ax1.legend(
    lines,
    labels,
    loc="upper center",
    bbox_to_anchor=(0.5, 1.15),
    ncol=3,
    frameon=False
)

# Reserve space for the legend
fig.tight_layout(rect=[0, 0, 1, 0.93])

st.pyplot(fig)
plt.close(fig)


stats_df = filtered_df[
    ["RENEWABLE_SHARE", "Avg_Actual"]
].dropna()

if (
    stats_df["RENEWABLE_SHARE"].nunique() < 2 or
    stats_df["Avg_Actual"].nunique() < 2
):
    st.warning(
        "Insufficient variation in the selected data "
        "to perform regression analysis."
    )
    st.stop()

if len(stats_df) < 3:
    st.warning(
        "Not enough valid observations for statistical analysis."
    )
    st.stop()

# Prepare data for key insights

insights_df = filtered_df[
    ["RENEWABLE_SHARE", "GAS_DEPENDENCY", "Avg_Actual"]
].dropna()

if len(insights_df) < 3:
    st.warning(
        "Not enough valid observations for correlation analysis."
    )
    st.stop()

if (
    insights_df["RENEWABLE_SHARE"].nunique() < 2 or
    insights_df["GAS_DEPENDENCY"].nunique() < 2 or
    insights_df["Avg_Actual"].nunique() < 2
):
    st.warning(
        "Insufficient variation in the selected data "
        "to perform correlation analysis."
    )
    st.stop()


renewable_correlation = insights_df[
    ["RENEWABLE_SHARE", "Avg_Actual"]
].corr().iloc[0, 1]

gas_correlation = insights_df[
    ["GAS_DEPENDENCY", "Avg_Actual"]
].corr().iloc[0, 1]


# Renewable share vs carbon intensity
st.divider()
st.header("04 -- Statistical Analysis")

fig, ax = plt.subplots(figsize=(10, 5))

# Scatter plot
ax.scatter(
    stats_df["RENEWABLE_SHARE"],
    stats_df["Avg_Actual"],
    alpha=0.6,
    label="Daily observations"
)

# Calculate linear regression
slope, intercept = np.polyfit(
    stats_df["RENEWABLE_SHARE"],
    stats_df["Avg_Actual"],
    1
)
equation = f"y = {slope:.2f}x + {intercept:.2f}"

# Generate regression line
x_values = np.linspace(
    stats_df["RENEWABLE_SHARE"].min(),
    stats_df["RENEWABLE_SHARE"].max(),
    100
)

y_values = slope * x_values + intercept

ax.plot(
    x_values,
    y_values,
    color="red",
    linewidth=2,
    label="Linear regression"
)


# Chart formatting
ax.set_xlabel("Renewable Share (%)")
ax.set_ylabel("Carbon Intensity (gCO₂/kWh)")
ax.set_title("Relationship Between Renewable Share and Carbon Intensity")
# Legend
ax.legend(
    loc="lower left",
    bbox_to_anchor=(0, 1.02),
    frameon=False
)

ax.grid(True, alpha=0.3)


# Regression equation
ax.text(
    1,
    1.02,
    equation,
    transform=ax.transAxes,
    fontsize=10,
    horizontalalignment="right",
    verticalalignment="bottom"
)

fig.tight_layout()
st.pyplot(fig)

plt.close(fig)

# Prepare data for statistical analysis

# Calculate correlation
correlation = stats_df[
    ["RENEWABLE_SHARE", "Avg_Actual"]
].corr().iloc[0, 1]

r_squared = correlation ** 2

col1, col2 = st.columns(2)

col1.metric(
    "Pearson Correlation",
    f"{correlation:.3f}"
)

col2.metric(
    "R²",
    f"{r_squared:.3f}"
)

# Interpret the correlation

if correlation <= -0.7:
    interpretation = (
        "There is a strong negative relationship between "
        "renewable share and carbon intensity."
    )
elif correlation <= -0.3:
    interpretation = (
        "There is a moderate negative relationship between "
        "renewable share and carbon intensity."
    )
elif correlation < 0.3:
    interpretation = (
        "There is a weak linear relationship between "
        "renewable share and carbon intensity."
    )
elif correlation < 0.7:
    interpretation = (
        "There is a moderate positive relationship between "
        "renewable share and carbon intensity."
    )
else:
    interpretation = (
        "There is a strong positive relationship between "
        "renewable share and carbon intensity."
    )

st.info(interpretation)

# Key Insights

st.divider()
st.header("05 — Key Insights")

st.markdown(
    """
    The following observations summarise the relationships between
    electricity generation composition and carbon intensity
    over the selected period.
    """
)
# Interpret renewable relationship

if renewable_correlation <= -0.7:
    renewable_insight = (
        "Strong negative relationship: higher renewable "
        "penetration is associated with lower carbon intensity."
    )
elif renewable_correlation <= -0.3:
    renewable_insight = (
        "Moderate negative relationship: higher renewable "
        "penetration generally coincides with lower carbon intensity."
    )
elif renewable_correlation < 0.3:
    renewable_insight = (
        "Weak linear relationship: renewable penetration "
        "has a limited observed relationship with carbon intensity."
    )
elif renewable_correlation < 0.7:
    renewable_insight = (
        "Moderate positive relationship between renewable "
        "penetration and carbon intensity."
    )
else:
    renewable_insight = (
        "Strong positive relationship between renewable "
        "penetration and carbon intensity."
    )


# Interpret gas relationship

if gas_correlation >= 0.7:
    gas_insight = (
        "Strong positive relationship: higher gas dependency "
        "is associated with higher carbon intensity."
    )
elif gas_correlation >= 0.3:
    gas_insight = (
        "Moderate positive relationship: higher gas dependency "
        "generally coincides with higher carbon intensity."
    )
elif gas_correlation > -0.3:
    gas_insight = (
        "Weak linear relationship between gas dependency "
        "and carbon intensity."
    )
elif gas_correlation > -0.7:
    gas_insight = (
        "Moderate negative relationship between gas dependency "
        "and carbon intensity."
    )
else:
    gas_insight = (
        "Strong negative relationship between gas dependency "
        "and carbon intensity."
    )

col1, col2 = st.columns(2)

with col1:
    st.subheader("Renewable Generation")

    st.metric(
        "Correlation with Carbon Intensity",
        f"{renewable_correlation:.3f}"
    )
    
    st.caption(renewable_insight)
    

with col2:
    st.subheader("Gas Dependency")

    st.metric(
        "Correlation with Carbon Intensity",
        f"{gas_correlation:.3f}"
    )
    st.caption(gas_insight)



st.divider()
st.subheader("Overall System Interpretation")

if renewable_correlation <= -0.7 and gas_correlation >= 0.7:
    conclusion = (
        "The analysis indicates a strong relationship between "
        "electricity generation composition and carbon intensity. "
        "Higher renewable penetration coincides with lower carbon "
        "intensity, while greater gas dependency coincides with "
        "higher carbon intensity. This highlights the importance "
        "of renewable generation in reducing the carbon intensity "
        "of the GB electricity system."
    )

elif renewable_correlation <= -0.3 and gas_correlation >= 0.3:
    conclusion = (
        "The analysis indicates that renewable penetration and "
        "gas dependency are both meaningfully associated with "
        "carbon intensity, although the relationships are less "
        "pronounced over the selected period."
    )

else:
    conclusion = (
        "The relationships between generation composition and "
        "carbon intensity are less pronounced over the selected "
        "period. Other factors may be playing a more significant "
        "role in explaining daily changes in carbon intensity."
    )

st.write(conclusion)
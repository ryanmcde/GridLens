
import pandas as pd

from analysis.daily_summary import create_daily_summary, total_generation, renewable_generation
from analysis.daily_carbon_summary import create_daily_carbon_summary, test
from analysis.analysis import calculate_daily_generation_change_pct, calculate_renewable_share

def create_combined_summary(total_generation, renewable_generation, intensity_df):

    daily_summary = create_daily_summary(total_generation, renewable_generation)
    daily_carbon_summary = create_daily_carbon_summary(intensity_df)
    print("Generation dates:")
    print(daily_summary["Date"].min(), daily_summary["Date"].max())

    print("Carbon intensity dates:")
    print(daily_carbon_summary["Date"].min(), daily_carbon_summary["Date"].max())
    combined_summary = pd.merge(
        daily_summary,
        daily_carbon_summary,
        on="Date",
        how="left"
    )

    return combined_summary

combined_summary = create_combined_summary(
    total_generation,
    renewable_generation,
    test
)

combined_summary = calculate_daily_generation_change_pct(combined_summary)
combined_summary = calculate_renewable_share(combined_summary)
print(combined_summary)


correlation = combined_summary[
    "renewable_share_pct"
].corr(combined_summary["Avg_Actual"])

print(correlation)

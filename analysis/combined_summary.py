import numpy as np
import pandas as pd

from analysis.daily_carbon_summary import create_daily_carbon_summary
from analysis.daily_generation import create_daily_generation
from ingestion.neso_generation import get_generation_data
from ingestion.carbon_intensity import fetch_carbon_intensity
from analysis.analysis import calculate_carbon_correlation,create_kpi_summary, test_renewable_carbon_relationship , test_gas_carbon_relationship, test_total_gas_carbon_relationship, test__gas_var_relationship

def create_combined_summary(generation_df, intensity_df):

    generation_df = generation_df.reset_index().copy()
    intensity_df = intensity_df.copy()

    generation_df["DATE"] = pd.to_datetime(
        generation_df["DATE"]
    ).dt.normalize()

    intensity_df["DATE"] = pd.to_datetime(
        intensity_df["DATE"]
    ).dt.normalize()

    combined_summary = pd.merge(
        generation_df,
        intensity_df,
        on="DATE",
        how="left"
    )

    return combined_summary

start_date = "2026-01-01"
end_date = "2026-07-01"

# Get Data
raw_generation = get_generation_data(start_date, end_date)
raw_intensity = fetch_carbon_intensity(start_date, end_date)

#transform raw data
generation_df = create_daily_generation(raw_generation)
intensity_df = create_daily_carbon_summary(raw_intensity)

# 3. Combine daily datasets
combined_df = create_combined_summary(
    generation_df,
    intensity_df
)

print(combined_df)

kpi_df = create_kpi_summary(combined_df)


corr = calculate_carbon_correlation(kpi_df)
print(corr)

corr_2 = test_renewable_carbon_relationship(kpi_df)

print(corr_2)


corr_3 = test_gas_carbon_relationship(kpi_df)
print(corr_3)

corr_4 = test_total_gas_carbon_relationship(combined_df)
print(corr_4)

corr_5 = test__gas_var_relationship(kpi_df)
print(corr_5)
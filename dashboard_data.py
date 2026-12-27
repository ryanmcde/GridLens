from pathlib import Path
from analysis.statistical_analysis import add_season_column
import pandas as pd

from analysis.daily_generation import create_daily_generation
from analysis.daily_carbon_summary import create_daily_carbon_summary
from analysis.analysis import (
    create_kpi_summary
)


# File locations
BASE_DIR = Path(__file__).resolve().parent

GENERATION_FILE = (
    BASE_DIR / "data" / "raw" /
    "neso_generation_2026-01-01_2026-07-01.csv"
)

CARBON_FILE = (
    BASE_DIR / "data" / "raw" /
    "carbon_intensity_2026-01-01_2026-07-01.csv"
)


def load_dashboard_data():



    # Check files exist
    if not GENERATION_FILE.exists():
        raise FileNotFoundError(GENERATION_FILE)

    if not CARBON_FILE.exists():
        raise FileNotFoundError(CARBON_FILE)

    # Load raw data
    raw_generation = pd.read_csv(GENERATION_FILE)

    raw_intensity = pd.read_csv(CARBON_FILE)


    # Validate required columns
    required_generation = [
        "DATETIME",
        "GAS",
        "COAL",
        "NUCLEAR",
        "WIND",
        "WIND_EMB",
        "SOLAR",
        "HYDRO",
        "BIOMASS",
        "OTHER",
        "STORAGE",
        "IMPORTS",
        "GENERATION",
        "RENEWABLE"
    ]

    required_intensity = [
        "From",
        "Actual"
    ]

    missing_generation = set(required_generation) - set(raw_generation.columns)
    missing_intensity = set(required_intensity) - set(raw_intensity.columns)

    if missing_generation:
        raise ValueError(
            f"Generation data is missing columns: {missing_generation}"
        )

    if missing_intensity:
        raise ValueError(
            f"Carbon intensity data is missing columns: {missing_intensity}"
        )   

    # Convert timestamps
    raw_generation["DATETIME"] = pd.to_datetime(
        raw_generation["DATETIME"]
    )

    raw_intensity["From"] = pd.to_datetime(
        raw_intensity["From"],
        utc=True
    )



    # Transform raw data into daily summaries
    generation_df = create_daily_generation(
        raw_generation
    )

    intensity_df = create_daily_carbon_summary(
        raw_intensity
    )

    # Combine datasets
    generation_df = generation_df.reset_index()


    generation_df["DATE"] = pd.to_datetime(
        generation_df["DATE"]
    )

    intensity_df["DATE"] = pd.to_datetime(
        intensity_df["DATE"]
    )
    # Validate daily date ranges
    if generation_df["DATE"].isna().any():
        raise ValueError("Missing dates found in generation data")

    if intensity_df["DATE"].isna().any():
        raise ValueError("Missing dates found in carbon intensity data")

    
    # Check for duplicate dates
    if generation_df["DATE"].duplicated().any():
        raise ValueError("Duplicate dates found in generation data")

    if intensity_df["DATE"].duplicated().any():
        raise ValueError("Duplicate dates found in carbon intensity data")
    
    
    # Align carbon intensity date range with generation data
    start_date = generation_df["DATE"].min()
    end_date = generation_df["DATE"].max()

    intensity_df = intensity_df[
        (intensity_df["DATE"] >= start_date) &
        (intensity_df["DATE"] <= end_date)
    ].copy()

    # Check date coverage
    if set(generation_df["DATE"]) != set(intensity_df["DATE"]):
        raise ValueError(
            "Generation and carbon intensity datasets "
            "do not cover the same dates"
        )



    # Combine datasets
    combined_df = pd.merge(
        generation_df,
        intensity_df,
        on="DATE",
        how="left"
    )

    # Validate merged dataset
    if len(combined_df) != len(generation_df):
        raise ValueError(
            "Unexpected number of records after merging datasets"
        )

    if combined_df["Avg_Actual"].isna().any():
        raise ValueError(
            "Missing carbon intensity values after merging datasets"
        )
    


    # Create KPI and full summary datasets
    kpi_df, full_summary_df = create_kpi_summary(
        combined_df
    )

 

    full_summary_df = add_season_column(full_summary_df)


    # Sort chronologically
    full = full_summary_df.sort_values(
        "DATE"
    ).reset_index(drop=True)

    kpi = kpi_df.sort_values(
        "DATE"
    ).reset_index(drop=True)
   
    # Final data validation
    required_kpi_columns = [
        "Avg_Actual",
        "RENEWABLE_SHARE",
        "GAS_DEPENDENCY"
    ]

    required_full_columns = [
    "Avg_Actual",
    "RENEWABLE_SHARE",
    "GAS_DEPENDENCY",
    "SEASON"
    ]
    if full.empty or kpi.empty:
        raise ValueError(
            "Dashboard datasets are empty"
        )
    
    if full[required_full_columns].isna().any().any():
        raise ValueError(
            "Missing values found in final dashboard dataset"
        )

    if kpi[required_kpi_columns].isna().any().any():
        raise ValueError(
            "Missing values found in final KPI dataset"
        )

    if full["DATE"].duplicated().any():
        raise ValueError(
            "Duplicate dates found in final dashboard dataset"
        )

    if not full["DATE"].is_monotonic_increasing:
        raise ValueError(
            "Dashboard dates are not in chronological order"
        )
    return kpi, full

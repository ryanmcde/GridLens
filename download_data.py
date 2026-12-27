import pandas as pd


from ingestion.neso_generation import get_generation_data
from ingestion.carbon_intensity import fetch_carbon_intensity


# Define the analysis period
START_DATE = "2026-01-01"
END_DATE = "2026-07-01"


def download_all_data():

    print("Starting GridLens data acquisition...")
    print(f"Analysis period: {START_DATE} to {END_DATE}")

    # Retrieve NESO generation data
    print("\nRetrieving generation data...")

    generation_df = get_generation_data(
        START_DATE,
        END_DATE
    )

    if generation_df is None or generation_df.empty:
        raise ValueError("Generation data retrieval failed")

    print(f"Generation records retrieved: {len(generation_df):,}")

    # Retrieve carbon intensity data
    print("\nRetrieving carbon intensity data...")

    carbon_df = fetch_carbon_intensity(
        START_DATE,
        END_DATE
    )

    if carbon_df is None or carbon_df.empty:
        raise ValueError("Carbon intensity data retrieval failed")

    print(f"Carbon intensity records retrieved: {len(carbon_df):,}")

    print("\nGridLens data acquisition completed successfully.")


    # Validate date coverage
    generation_start = generation_df["DATETIME"].min().date()
    generation_end = generation_df["DATETIME"].max().date()

    carbon_df["From"] = pd.to_datetime(carbon_df["From"])

    carbon_start = carbon_df["From"].min().date()
    carbon_end = carbon_df["From"].max().date()

    print("\nData coverage:")
    print(f"Generation: {generation_start} to {generation_end}")
    print(f"Carbon intensity: {carbon_start} to {carbon_end}")

    # Check expected date coverage
    expected_start = pd.Timestamp(START_DATE).date()
    expected_end = (pd.Timestamp(END_DATE) - pd.Timedelta(days=1)).date()

    if generation_start != expected_start or generation_end != expected_end:
        raise ValueError("Generation data does not cover the expected date range")

    if carbon_start > expected_start or carbon_end < expected_end:
        raise ValueError("Carbon intensity data does not cover the expected date range")

if __name__ == "__main__":
    download_all_data()

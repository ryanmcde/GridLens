import pandas as pd

def create_daily_generation(df):

    df = df.copy()

    fuel_columns = [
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

    df["DATETIME"] = pd.to_datetime(df["DATETIME"])

    df[fuel_columns] = df[fuel_columns].apply(
        pd.to_numeric,
        errors="coerce"
    )

    if df[fuel_columns].isna().any().any():
        raise ValueError("Missing or invalid generation values found")

    df["DATE"] = df["DATETIME"].dt.date

    generation_df = (
        df.groupby("DATE")[fuel_columns].sum()
    ) * 0.5

    return generation_df

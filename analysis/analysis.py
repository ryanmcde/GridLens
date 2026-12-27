
import numpy as np


def calculate_renewable_share(df):

    df = df.copy()

    df["RENEWABLE_SHARE"] = np.nan

    valid_rows = df["GENERATION"].notna() & (df["GENERATION"] != 0)

    df.loc[valid_rows, "RENEWABLE_SHARE"] = (
        df.loc[valid_rows, "RENEWABLE"] /
        df.loc[valid_rows, "GENERATION"]
    ) * 100

    
    return df


def calculate_gas_dependency(df):
    
    df = df.copy()

    df["GAS_DEPENDENCY"] = np.nan

    valid_rows = df["GENERATION"].notna() & (df["GENERATION"] != 0)

    df.loc[valid_rows, "GAS_DEPENDENCY"] = (
        df.loc[valid_rows, "GAS"] /
        df.loc[valid_rows, "GENERATION"]
    ) * 100


    df = df.loc[:, ['DATE', 'GAS_DEPENDENCY']]
    return df


def calculate_generation_variability(df):

    df = df.copy()

    df["GENERATION_CHANGE"] = (
        df["GENERATION"].pct_change(fill_method=None) * 100
    )

    return df.loc[:, ["DATE", "GENERATION_CHANGE"]]

def create_kpi_summary(df):

    full_summary_df = df.copy()

    # Calculate derived metrics
    full_summary_df = calculate_renewable_share(full_summary_df)

    full_summary_df["GAS_DEPENDENCY"] = (
        calculate_gas_dependency(full_summary_df)["GAS_DEPENDENCY"]
    )

    full_summary_df["GENERATION_CHANGE"] = (
        calculate_generation_variability(full_summary_df)["GENERATION_CHANGE"]
    )

    # Create KPI dataset
    kpi_columns = [
        "DATE",
        "Avg_Actual",
        "RENEWABLE_SHARE",
        "GAS_DEPENDENCY",
        "GENERATION_CHANGE"
    ]

    kpi_df = full_summary_df[kpi_columns].copy()

    return kpi_df, full_summary_df


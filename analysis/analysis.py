import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.stats import pearsonr

def calculate_renewable_share(df):

    df = df.copy()

    df["RENEWABLE_SHARE"] = np.nan

    valid_rows = df["GENERATION"] != 0

    df.loc[valid_rows, "RENEWABLE_SHARE"] = (
        df.loc[valid_rows, "RENEWABLE"] /
        df.loc[valid_rows, "GENERATION"]
    ) * 100

    df.loc[
        (df["GENERATION"] == 0) |
        (df["GENERATION"].isna()),
        "RENEWABLE_SHARE"
    ] = np.nan
    
    df = df.loc[:, ['DATE', 'RENEWABLE_SHARE']]
    
    return df

def calculate_carbon_correlation(df):

   renewable_carbon_correlation =  df["RENEWABLE_SHARE"].corr(df["Avg_Actual"])
   gas_carbon_correlation = df["GAS_DEPENDENCY"].corr(df["Avg_Actual"])
   gen_var_carbon_correlation = df["GENERATION_CHANGE"].corr(df["Avg_Actual"])
   
   combined_correlation = (f"Renewable_Share Correlation: {renewable_carbon_correlation:.3f}" ,
                           f"Gas Correlation: {gas_carbon_correlation:.3f}",
                            f"Generation change Correlation: {gen_var_carbon_correlation:.3f}"   )
   return combined_correlation

def plot_renewables_carbon_relationship(df):
    ax = plt.subplot()
    ax.scatter(df["RENEWABLE_SHARE"], df["Avg_Actual"])
    ax.set_title("Renewable share Vs Average actual carbon intensity")
    ax.set_xlabel("Renewable Share (%)")
    ax.set_ylabel("Avg_Actual (gCO₂e/kWh)")

    m, c = np.polyfit(df["RENEWABLE_SHARE"], df["Avg_Actual"], 1)
    y_fit = m*df["RENEWABLE_SHARE"] + c
    ax.plot(df["RENEWABLE_SHARE"],y_fit)

    corr = calculate_carbon_correlation(df)
    ax.text(0.7, 0.95, f"Correlation: {corr:.3f}",
            transform=ax.transAxes)
    
    plt.show()
    return 

def calculate_gas_dependency(df):
    
    df = df.copy()

    df["GAS_DEPENDENCY"] = np.nan

    valid_rows = df["GENERATION"].notna() & (df["GENERATION"] != 0)

    df.loc[valid_rows, "GAS_DEPENDENCY"] = (
        df.loc[valid_rows, "GAS"] /
        df.loc[valid_rows, "GENERATION"]
    ) * 100

    df.loc[
        (df["GENERATION"] == 0) |
        (df["GENERATION"].isna()),
        "GAS_DEPENDENCY"
    ] = np.nan
    df = df.loc[:, ['DATE', 'GAS_DEPENDENCY']]
    return df


def calculate_generation_variablilty(df):
    df = df.copy()
    df["GENERATION_CHANGE"] = (df["GENERATION"]
                                   .pct_change(fill_method=None)
                                   *100)
    df = df.loc[:, ['DATE', 'GENERATION_CHANGE']]
    return df

def create_kpi_summary(df):

   renewable_share_df = calculate_renewable_share(df)
   gas_dependency_df = calculate_gas_dependency(df)
   generation_change_df = calculate_generation_variablilty(df)

   df = df.copy()

   kpi_df = df[["DATE"]].copy()

   # First Merge
   renewable_share_df = pd.merge(
        kpi_df,
        renewable_share_df,
        on="DATE",
        how="left"
    )
        

   # Second Merge
   renewable_gas_df = pd.merge(
        renewable_share_df,
        gas_dependency_df,
        on="DATE",
        how="left"
    )

   # Third Merge
   renewable_gas_generation_df = pd.merge(
        renewable_gas_df,
        generation_change_df,
        on="DATE",
        how="left"
    )

   carbon_intensity_df = df.loc[:, ['DATE', 'Avg_Actual']]

   # Final Merge 
   kpi_df = pd.merge(
        carbon_intensity_df,
        renewable_gas_generation_df,
        on="DATE",
        how="left"
    )
   return kpi_df


def test_renewable_carbon_relationship(df):
    test_df = df.loc[:, ["RENEWABLE_SHARE", "Avg_Actual"]].dropna()

    correlation, p_value = pearsonr(
        test_df["RENEWABLE_SHARE"],
        test_df["Avg_Actual"]
    )

    return correlation, p_value


def test_gas_carbon_relationship(df):
    test_df = df.loc[:, ["GAS_DEPENDENCY", "Avg_Actual"]].dropna()

    correlation, p_value = pearsonr(
        test_df["GAS_DEPENDENCY"],
        test_df["Avg_Actual"]
    )

    return correlation, p_value


def test_total_gas_carbon_relationship(df):
    test_df = df.loc[:, ["GAS", "Avg_Actual"]].dropna()

    correlation, p_value = pearsonr(
        test_df["GAS"],
        test_df["Avg_Actual"]
    )

    return correlation, p_value

def test__gas_var_relationship(df):
    test_df = df.loc[:, ["GENERATION_CHANGE", "Avg_Actual"]].dropna()

    correlation, p_value = pearsonr(
        test_df["GENERATION_CHANGE"],
        test_df["Avg_Actual"]
    )

    return correlation, p_value


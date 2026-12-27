import pandas as pd
import numpy as np
from scipy.stats import pearsonr,linregress
import statsmodels.formula.api as smf
from statsmodels.stats.outliers_influence import variance_inflation_factor


def add_season_column(df):

    df = df.copy()

    df["DATE"] = pd.to_datetime(df["DATE"])

    conditions = [
        df["DATE"].dt.month.isin([12, 1, 2]),
        df["DATE"].dt.month.isin([3, 4, 5]),
        df["DATE"].dt.month.isin([6, 7, 8]),
        df["DATE"].dt.month.isin([9, 10, 11])
    ]

    seasons = ["Winter", "Spring", "Summer", "Autumn"]

    df["SEASON"] = np.select(
        conditions,
        seasons,
        default="Unknown"
    )

    return df

def calculate_seasonal_averages(df):

    renewable_seasonal_summary = (
        df.groupby("SEASON")[["RENEWABLE_SHARE", "Avg_Actual"]]
        .mean()
    )

    generation_seasonal_summary  = (
        df.groupby("SEASON")[["GENERATION", "Avg_Actual"]]
        .mean()
    )

    gas_generation_summary  = (
        df.groupby("SEASON")[["GAS", "Avg_Actual"]]
        .mean()
    )

    gas_dependency_seasonal_average_summary= (
        df.groupby("SEASON")[["GAS_DEPENDENCY", "Avg_Actual"]]
        .mean()
    )
    

    seasonal_summary = pd.concat([renewable_seasonal_summary,generation_seasonal_summary,gas_generation_summary, gas_dependency_seasonal_average_summary], axis = 1, join = "inner")


    return seasonal_summary


def calculate_seasonal_correlations(df):



    seasonal_correlations = {}

    for season, seasonal_df in df.groupby("SEASON"):

        gas_slope, gas_intercept, gas_corr, gas_p_value, gas_stderr = linregress(
            seasonal_df["GAS_DEPENDENCY"],
            seasonal_df["Avg_Actual"]
        )

        ren_slope, ren_intercept, ren_corr, ren_p_value, ren_stderr = linregress(
            seasonal_df["RENEWABLE_SHARE"],
            seasonal_df["Avg_Actual"]
        )

        seasonal_correlations[season] = {
            "Gas dependency": {
                "Slope": gas_slope,
                "Intercept": gas_intercept,
                "Correlation": gas_corr,
                "P-value": gas_p_value,
                "Standard error": gas_stderr
            },
            "Renewable share": {
                "Slope": ren_slope,
                "Intercept": ren_intercept,
                "Correlation": ren_corr,
                "P-value": ren_p_value,
                "Standard error": ren_stderr
            }
        }

        results_df = pd.DataFrame.from_dict(
            {
                (season, metric): values
                for season, metrics in seasonal_correlations.items()
                for metric, values in metrics.items()
            },
            orient="index"
        )

        print(results_df.round(4))

    return results_df
def calculate_seasonal_regression(df):

    model = smf.ols(
        formula="Avg_Actual ~ RENEWABLE_SHARE * C(SEASON)",
        data=df
    ).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": 7}
    )

    return model
def calculate_multiple_regression(df):

    model = smf.ols(
        formula="Avg_Actual ~ RENEWABLE_SHARE + GAS_DEPENDENCY + C(SEASON)",
        data=df
    ).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": 7}
    )

    return model

def calculate_regression_residuals(model, df):

    residuals = df.copy()

    residuals["PREDICTED"] = model.predict(df)

    residuals["RESIDUAL"] = (
        residuals["Avg_Actual"] - residuals["PREDICTED"]
    )

    return residuals


def calculate_lagged_regression(df):

    model = smf.ols(
        formula="Avg_Actual ~ RENEWABLE_SHARE + GAS_DEPENDENCY + C(SEASON) + PREVIOUS_DAY_CARBON",
        data=df
    ).fit(
        cov_type="HAC",
        cov_kwds={"maxlags": 7}
    )

    return model
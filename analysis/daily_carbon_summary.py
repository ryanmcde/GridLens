import requests
import pandas as pd



#Analysis function
def create_daily_carbon_summary(intensity_df):

     grouped_intensity_df = (intensity_df.groupby(intensity_df["From"].dt.date))

     daily_carbon_summary = grouped_intensity_df.agg(
      Avg_Actual=("Actual", "mean"),
      Max_Actual=("Actual", "max"),
      Min_Actual=("Actual", "min"),
      Avg_Forecast=("Forecast", "mean")
     ) 
     daily_carbon_summary = daily_carbon_summary.reset_index(names="DATE") 
     daily_carbon_summary["DATE"] = pd.to_datetime(daily_carbon_summary["DATE"]).astype("datetime64[ns]")
     return daily_carbon_summary



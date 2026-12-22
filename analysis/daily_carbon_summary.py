import requests
import pandas as pd


# ingestion function
def fetch_carbon_intensity(start, end):

 try:
     base_url = "https://api.carbonintensity.org.uk/intensity"
     url = f"{base_url}/{start}/{end}"
     response = requests.get(url, timeout=15)
     response.raise_for_status()
     data = response.json()
     intensity_data = data["data"]

     #create dataframe
     intensity_df = pd.json_normalize(intensity_data)
     intensity_df = intensity_df.rename(columns={
     "from": "From",
     "to": "To",
     "intensity.forecast": "Forecast",
     "intensity.actual": "Actual",
     "intensity.index": "Index"
     })
     intensity_df["From"] = pd.to_datetime(intensity_df["From"], utc=True)
     intensity_df["To"] = pd.to_datetime(intensity_df["To"], utc=True)
     
     # Removing overlap boundary 
     start_dt = pd.to_datetime(start, utc=True)
     end_dt = pd.to_datetime(end, utc=True)

     intensity_df = intensity_df[
     (intensity_df["From"] >= start_dt) &
     (intensity_df["From"] < end_dt)
     ]
     intensity_df = intensity_df.reset_index(drop=True)
     return intensity_df

 except requests.exceptions.RequestException as e:
        print(f"API request failed: {e}")
        return None

 except (KeyError, IndexError, TypeError) as e:
        print(f"Unexpected API response structure: {e}")
        return None

#Analysis function
def create_daily_carbon_summary(intensity_df):

     grouped_intensity_df = (intensity_df.groupby(intensity_df["From"].dt.date))

     daily_carbon_summary = grouped_intensity_df.agg(
      Avg_Actual=("Actual", "mean"),
      Max_Actual=("Actual", "max"),
      Min_Actual=("Actual", "min"),
      Avg_Forecast=("Forecast", "mean")
     ) 
     daily_carbon_summary = daily_carbon_summary.reset_index(names="Date") 
     daily_carbon_summary["Date"] = pd.to_datetime(daily_carbon_summary["Date"]).astype("datetime64[ns]")
     return daily_carbon_summary

test = fetch_carbon_intensity(
    "2026-01-01T00:00Z",
    "2026-01-15T00:00Z"
)


daily_carbon_summary = create_daily_carbon_summary(test)

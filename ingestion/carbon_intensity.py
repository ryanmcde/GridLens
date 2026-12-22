import requests
import pandas as pd

API_URL = "https://api.carbonintensity.org.uk/intensity/factors"

def fetch_carbon_intensity():
 try:
     response = requests.get(API_URL, timeout=15)
     response.raise_for_status()
     data = response.json()
     intensity_data = data["data"][0]

     # convert to dataframe
     intensity_df = pd.DataFrame.from_dict(
     intensity_data,
     orient="index",
     columns=["carbon_intensity"]
     )
     intensity_df.index.name = "fuel_type"
     return intensity_df
 except requests.exceptions.RequestException as e:
        print(f"API request failed: {e}")
        return None

 except (KeyError, IndexError, TypeError) as e:
        print(f"Unexpected API response structure: {e}")
        return None

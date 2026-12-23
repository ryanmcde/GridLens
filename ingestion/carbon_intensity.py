
import pandas as pd
import requests

from pathlib import Path
from datetime import datetime
from datetime import timedelta


def fetch_carbon_intensity(start_date, end_date):

    # Validate date inputs
    try:
        start = datetime.strptime(start_date, "%Y-%m-%d")
        end = datetime.strptime(end_date, "%Y-%m-%d")

        if end <= start:
            raise ValueError("end_date must be after start_date")

    except ValueError as e:
        raise ValueError(f"Invalid date range: {e}")

    # Convert dates to API-compatible timestamps
    start_datetime = f"{start_date}T00:00Z"
    end_datetime = f"{end_date}T00:00Z"

    # Set up local cache
    data_path = (
        Path(__file__).resolve().parent.parent
        / "data"
        / "raw"
    )

    filename = f"carbon_intensity_{start_date}_{end_date}.csv"
    file_path = data_path / filename

    # Check whether data already exists
    if file_path.exists():

        print("Loading carbon intensity data from cache")

        intensity_df = pd.read_csv(file_path)

    else:

        # Request historical carbon intensity data

     try:
         # API Day limit 
            current_date = start
            all_records = []

            while current_date < end:
                next_date = current_date + timedelta(days=30)

                if next_date > end:
                    next_date = end
                print(current_date,next_date)

                

                request_start = current_date.strftime("%Y-%m-%d")
                request_end = next_date.strftime("%Y-%m-%d")
            
                start_datetime = f"{request_start}T00:00Z"
                end_datetime = f"{request_end}T00:00Z"

                url = (
                    "https://api.carbonintensity.org.uk/intensity/"
                    f"{start_datetime}/{end_datetime}")
                response = requests.get(url, timeout=15)
                response.raise_for_status()

                data = response.json()
                records = data["data"]
                if not records:
                        break

                all_records.extend(records)


                current_date = next_date
            intensity_df = pd.json_normalize(all_records)



     except requests.exceptions.RequestException as e:
            print(f"API request failed: {e}")
            return None

     except (KeyError, IndexError, TypeError) as e:
            print(f"Unexpected API response structure: {e}")
            return None

    # Standardise column names
    intensity_df.rename(
        columns={
            "from": "From",
            "to": "To",
            "intensity.forecast": "Forecast",
            "intensity.actual": "Actual",
            "intensity.index": "Index"
        },
        inplace=True
    )

    # Convert timestamps to datetime
    intensity_df["From"] = pd.to_datetime(intensity_df["From"])
    intensity_df["To"] = pd.to_datetime(intensity_df["To"])

    # Save data locally if not already cached
    if not file_path.exists():

        data_path.mkdir(parents=True, exist_ok=True)

        intensity_df.to_csv(file_path, index=False)

        print("Carbon intensity data saved to cache")

    return intensity_df
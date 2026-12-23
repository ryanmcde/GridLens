import pandas as pd
import requests
from datetime import datetime
from pathlib import Path

url = "https://api.neso.energy/api/3/action/datastore_search"

def validate_generation_data(df):

    # Check required columns
    required_columns = {
        "DATETIME",
        "GENERATION",
        "RENEWABLE",
        "CARBON_INTENSITY"
 }

    if not required_columns.issubset(df.columns):
        raise ValueError("DataFrame is missing required columns")
    
    # Check datafram isn't empty
    if df.empty:
     raise ValueError("Dataframe is empty")
    
    # Check for duplicate entries
    if df["DATETIME"].duplicated().any():
     raise ValueError("Dataframe has duplicate entries")

    return True




def get_generation_data(start_date, end_date):

    # Validate dates
    start_date = datetime.strptime(start_date, "%Y-%m-%d")
    end_date = datetime.strptime(end_date, "%Y-%m-%d")

    if end_date <= start_date:
        raise ValueError("end_date must be after start_date")

    # Standardise date format
    start_date = start_date.strftime("%Y-%m-%d")
    end_date = end_date.strftime("%Y-%m-%d")

    # Define file location
    data_path = Path(__file__).resolve().parent.parent / "data" / "raw"

    filename = f"neso_generation_{start_date}_{end_date}.csv"
    file_path = data_path / filename

    # Check local storage first
    if file_path.exists():

        print("Loading existing data...")

        df = pd.read_csv(
            file_path,
            parse_dates=["DATETIME"]
        )

            # DATA VALIDITY CHECKS
        
        validate_generation_data(df)

        print("Data passes checks")
        return df

    # Retrieve data from NESO
    print("Retrieving data from NESO...")

    url = "https://api.neso.energy/api/3/action/datastore_search_sql"
    resource_id = "f93d1835-75bc-43e5-84ad-12472b180a98"

    sql_query = f"""
    SELECT *
    FROM "{resource_id}"
    WHERE "DATETIME" >= '{start_date}'
    AND "DATETIME" < '{end_date}'
    ORDER BY "DATETIME" ASC
    """

    response = requests.get(
        url,
        params={"sql": sql_query}
    )

    response.raise_for_status()

    data = response.json()
    records = data["result"]["records"]

    df = pd.DataFrame(records)

    df["DATETIME"] = pd.to_datetime(df["DATETIME"])
    df = df.sort_values("DATETIME").reset_index(drop=True)
   
    # DATA VALIDITY CHECKS

    validate_generation_data(df)

    print("Data passes checks")
        

    # Save locally
    data_path.mkdir(parents=True, exist_ok=True)
    df.to_csv(file_path, index=False)

    print(f"Data saved to {file_path}")

    return df





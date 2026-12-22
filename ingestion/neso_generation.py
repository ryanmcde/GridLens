import pandas as pd
import requests
from datetime import datetime
from pathlib import Path

url = "https://api.neso.energy/api/3/action/datastore_search"

# API settings
"""resource_id = "f93d1835-75bc-43e5-84ad-12472b180a98"
limit = 100
max_pages = 3

offset = 0
all_records = []

# Retrieve data in batches
while offset < limit * max_pages:

    params = {
        "resource_id": resource_id,
        "limit": limit,
        "offset": offset,
        "sort": "DATETIME asc"
    }

    response = requests.get(url, params=params)
    response.raise_for_status()

    data = response.json()

    records = data["result"]["records"]

    # Stop if no more records are returned
    if not records:
        break

    all_records.extend(records)

    print(f"Retrieved {len(records)} records. Total: {len(all_records)}")

    offset += len(records)

    # Stop if the final batch is smaller than requested
    if len(records) < limit:
        break

# Convert retrieved records into DataFrame
df = pd.DataFrame(all_records)

# Clean and standardise
df["DATETIME"] = pd.to_datetime(df["DATETIME"])
df = df.sort_values("DATETIME").reset_index(drop=True)
df = df.drop(columns=["_id"])

print("\nFinal dataset:")
print(df.shape)
print(df.head()) """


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

def load_generation_data(filename):

    # Define storage location
    data_path = Path(__file__).resolve().parent.parent / "data" / "raw"

    # Define full file path
    file_path = data_path / filename

    # Check whether file exists
    if not file_path.exists():
        raise FileNotFoundError(f"File not found: {file_path}")

    # Load CSV into DataFrame
    df = pd.read_csv(
        file_path,
        parse_dates=["DATETIME"]
    )

    print(f"Data successfully loaded from {file_path}")

    return df

df = get_generation_data("2026-05-23", "2026-05-25")

print(df.shape)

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


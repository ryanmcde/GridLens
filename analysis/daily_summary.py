import pandas as pd
import sqlite3

conn = sqlite3.connect("data/gridlens.db")

from ingestion.data_retrieval import (
    get_daily_total_generation,
    get_daily_renewable_generation
)

total_generation = get_daily_total_generation(conn)
renewable_generation = get_daily_renewable_generation(conn)

print(total_generation.head())
print(renewable_generation.head())

def create_daily_summary(total_generation, renewable_generation):
    daily_summary = pd.merge(total_generation,
                             renewable_generation, 
                             on = "date", 
                             how = 'left')
    daily_summary["date"] = pd.to_datetime(daily_summary["date"]).astype("datetime64[ns]")
    daily_summary = daily_summary.rename(columns={"date": "Date"})
    return daily_summary

conn.close()

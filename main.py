import sqlite3
import pandas as pd

from data_retrieval import (
    get_daily_total_generation,
    get_daily_renewable_generation
)

from daily_summary import create_daily_summary

from analysis import (
    calculate_renewable_share,
    calculate_daily_generation_change_pct
)

# Connect to database
conn = sqlite3.connect("data/gridlens.db")

# Retrieve data
total_generation = get_daily_total_generation(conn)
renewable_generation = get_daily_renewable_generation(conn)

conn.close()

# Integrate data
daily_summary = create_daily_summary(
    total_generation,
    renewable_generation
)

# Perform analysis
daily_summary = calculate_renewable_share(daily_summary)
daily_summary = calculate_daily_generation_change_pct(daily_summary)

print(daily_summary)
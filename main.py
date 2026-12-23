import sqlite3
import pandas as pd

from ingestion.neso_generation import get_generation_data
from analysis.daily_generation import create_daily_generation

df = get_generation_data(
    "2026-01-01",
    "2026-01-05"
)

generation_df = create_daily_generation(df)

print(generation_df)
import pandas as pd
import sqlite3

# Connect to the GridLens database
conn = sqlite3.connect("data/gridlens.db")


# total_generation
def get_daily_total_generation(conn):
    total_generation = pd.read_sql_query("""
     SELECT date, SUM(generation_mwh) as total_generation
     FROM generation
     GROUP BY date
     ORDER BY date;
   """, conn)
    return total_generation

# renewable_generation
def get_daily_renewable_generation(conn):
    renewable_generation = pd.read_sql_query("""
     SELECT date, SUM(generation_mwh) as renewable_generation
     FROM generation
     WHERE is_renewable = 1
     GROUP BY date
     ORDER BY date;
   """, conn)
    return renewable_generation



conn.close()
import pandas as pd

def calculate_renewable_share(df):
    df["renewable_share_pct"] = (df["renewable_generation"]
                       /df["total_generation"])*100
    return df

def calculate_daily_generation_change_pct(df):
    df["daily_generation_change"] = df["total_generation"].pct_change()*100
    return df



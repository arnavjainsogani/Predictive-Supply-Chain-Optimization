import pandas as pd
import numpy as np

def add_time_features(df, date_col='date'):
    df = df.copy()
    df['weekofyear'] = df[date_col].dt.isocalendar().week.astype(int)
    df['year'] = df[date_col].dt.year
    df['month'] = df[date_col].dt.month
    df['dow'] = df[date_col].dt.dayofweek
    return df

def create_lags(df, group_cols, target_col, lags=(1,2,3,4,12,26,52)):
    df = df.sort_values(group_cols + ['date']).copy()
    for L in lags:
        df[f'{target_col}_lag{L}'] = df.groupby(group_cols)[target_col].shift(L)
    return df

def rolling_stats(df, group_cols, target_col, windows=(4,12,26)):
    df = df.sort_values(group_cols + ['date']).copy()
    for w in windows:
        df[f'{target_col}_rollmean{w}'] = df.groupby(group_cols)[target_col].rolling(w).mean().reset_index(level=group_cols, drop=True)
        df[f'{target_col}_rollstd{w}'] = df.groupby(group_cols)[target_col].rolling(w).std().reset_index(level=group_cols, drop=True)
    return df

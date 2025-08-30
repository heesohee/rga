from .base_classes import Dataset

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from dateutil.relativedelta import relativedelta # 241213

import sys

"""""""""""""""""""""
filtering_data
"""""""""""""""""""""

def filtering_data(raw_df, my_variant) -> pd.DataFrame: 
    """
    :returns:
    columns: region:str, date:datetime, lineage:str, count:int
    str: date_from:datetime
    """

    raw_df['region'] = 'South Korea'
    raw_df['date'] = pd.to_datetime(raw_df['date'])

    date_to = raw_df[raw_df['lineage'].str.startswith(my_variant)]['date'].max()
    date_from = raw_df['date'].min() 
    
    if pd.isna(date_to) or (date_to - raw_df['date'].min()).days < 30:
        raise ValueError("Insufficient date range: At least one month of data is required.")

    filtered_df = raw_df[(raw_df['date']>date_from) & (raw_df['date']<=date_to)]
    filtered_df = filtered_df[['date', 'region', 'lineage']]
    filtered_df = filtered_df.sort_values(by='date').reset_index(drop=True)
    filtered_df['count'] = 1
    filtered_df['count'] = filtered_df['count'].astype(int)
    filtered_df = filtered_df.groupby(['date', 'region', 'lineage'], 
                                      as_index=False).agg({'count': 'sum'})
    return filtered_df, date_from

"""""""""""""""""""""
load_data_cases
load_data_variants
load_data
"""""""""""""""""""""

def load_data_cases(filtered_df) -> pd.DataFrame:
    """
    :returns: 
    columns: date:datetime, region:str, cases:int, t:int
    """
    case_data = filtered_df[['date','region','count']].reset_index(drop=True)
    case_data.columns = ['date','region','cases']
    case_data = case_data.groupby(['date','region'], as_index=False).agg({'cases': 'sum'})
    case_data["date"] = pd.to_datetime(case_data.date)
    case_data["t"] = (case_data.date - case_data.date.min()).dt.days
    case_data.columns = ['date','region','cases','t']

    return case_data


def load_data_variants(filtered_df, my_variant) -> pd.DataFrame:
    """
    :returns: columns: date:datetime, region:str, sequenced:int, my_variant:int, original:int
    """   

    all_df = filtered_df[:]
    all_df = all_df[['date','region','count']].reset_index(drop=True)
    all_df.columns = ['date','region','sequenced']
    all_df = all_df.sort_values(by='date').reset_index(drop=True)
    all_df = all_df.groupby(['date','region'], as_index=False).agg({'sequenced': 'sum'})

    var_df = filtered_df[filtered_df['lineage'].str.startswith(my_variant)][['date','region', 'count']]
    var_df = var_df.groupby(['date', 'region'])['count'].sum().reset_index() # 241107 추가
    
    var_df.rename(columns={'count':my_variant}, inplace=True)

    var_data = pd.merge(all_df, var_df, on=['date','region'], how='left')
    var_data[my_variant] = var_data[my_variant].fillna(0).astype(int)
    var_data['original'] = var_data['sequenced'] - var_data[my_variant]

    return var_data

def load_data(raw_df, my_variant): 
    filtered_df, date_from = filtering_data(raw_df, my_variant) 
    return Dataset(
        load_data_cases(filtered_df),
        load_data_variants(filtered_df, my_variant))


"""""""""""""""""""""
데이터 전처리 및 통계 요약
to_data_whole
join_dataset
count_figure
"""""""""""""""""""""

    
def to_data_whole(data: Dataset) -> Dataset:
    data_cases = data.cases \
        .groupby(["date", "t"]) \
        .aggregate({"cases": "sum"}) \
        .reset_index()
    data_variants = data.variants \
        .groupby(["date"]) \
        .aggregate({"sequenced": "sum", data.variants.columns[3]: "sum", "original": "sum"}) \
        .reset_index()
    return Dataset(data_cases, data_variants)


def join_dataset(data: Dataset) -> pd.DataFrame:
    if "region" in data.cases:
        join_cols = ["date", "region"]
    else:
        join_cols = "date"
    return data.cases.merge(data.variants, on=join_cols, how="inner")



def count_figure(data: Dataset):
    my_variant = join_dataset(to_data_whole(data)).columns[4]
    
    df_weekly = join_dataset(to_data_whole(data)).resample('W-Mon', on='date').sum()
    df_weekly = df_weekly[['cases', 'sequenced', my_variant, 'original']]
    
    plt.figure(figsize=(15, 3))
    bar_width = 0.25
    bar_positions = np.arange(len(df_weekly))
    
    # Line plot (All cases)
    plt.plot(bar_positions, df_weekly['cases'], marker='o', color='dodgerblue', label='Total cases', linestyle='-')
    # Bar plot (New Variant)
    plt.bar(bar_positions + bar_width, df_weekly[my_variant], bar_width, color='tomato', label=f'{my_variant}*')
    plt.xticks(bar_positions, df_weekly.index.strftime('%Y-%m-%d'), rotation=45)
    
    for i, value in enumerate(df_weekly['cases']):
        plt.text(i, value + value * 0.03, str(value), ha='center', va='bottom', fontsize=8)  # 숫자 위치 조정
    for i, value in enumerate(df_weekly[my_variant]):
        plt.text(i + bar_width, value + value * 0.03, str(value), ha='center', va='bottom', fontsize=8, color='black')  # 숫자 위치 조정
    
    plt.title(f'Weekly counts of total cases and {my_variant}* for 6 months')
    plt.xlabel(f'Weeks')
    plt.ylabel(f'Count')
    plt.legend()
    
    plt.show()



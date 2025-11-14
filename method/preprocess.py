
import numpy as np
import pandas as pd
from datacls import charger
from datacls import base

from model import model as forecast_model
from method import preprocess


def predict_data(past_station_base_df, car_df, future_df, time_base_df, row_data):
    
    HIGH_PERCENT = row_data.high_percent
    SLOW_TO_FAST = row_data.slow_to_fast
    
    charger_model_data = time_base_df[['charge']]
    charger_model_data = charger_model_data.resample('D').sum()
    
    future_charge_df = __predict_model(charger_model_data, car_df, future_df)
    demand_station_count_df = __predict_model(past_station_base_df[['count']], car_df, future_df)
    
    demand_station_count_df = preprocess.balance_forecast_data(future_charge_df, demand_station_count_df, HIGH_PERCENT, SLOW_TO_FAST)
    
    return demand_station_count_df

def __predict_model(data, add_data, future_df):
    
    fmc = forecast_model.ForecastModel()
    
    data = data * add_data.values
    data = fmc.predict_value(data, future_df)
    
    return data / add_data.values.max()

def make_time_base_df(date_data:base.DateData, charge: charger.Charger):
    time_base_df = pd.DataFrame(index=date_data.date_to_minute(date_data.past_date), columns = ['charge', 'count']).fillna(0)
        
    for charge, start, end in charge.count_df[['charge', 'start', 'end']].values:
        time_base_df.loc[start:end, ['charge', 'count']] += [charge/(end-start).total_seconds()/60, 1]

    return time_base_df


def make_part_station_count(base_df:pd.DataFrame, charge:charger.Charger, row_data, name):
    
        TOTAL_FAST_COUNT, TOTAL_SLOW_COUNT = row_data.get_total_station_count(name)
        USED_COUNT = charge.length
        SLOW_CALIBRATE = row_data.slow_calibration
        FAST_CALIBRATE = row_data.fast_calibration
        HIGH_PERCENT = row_data.high_percent

        past_station_base_df = pd.DataFrame(columns=['slow', 'fast', 'count', 'slow_station', 'fast_station'])
        
        for part_time, df in base_df[['count']].resample('D'):

            infra_ration = charge.get_infra(part_time)/USED_COUNT
            
            df = df['count'].values
            slow_max, slow_station = __balancing_count(df, TOTAL_SLOW_COUNT, USED_COUNT, infra_ration, SLOW_CALIBRATE, HIGH_PERCENT)
            fast_max, fast_station = __balancing_count(df, TOTAL_FAST_COUNT, USED_COUNT, infra_ration, FAST_CALIBRATE, HIGH_PERCENT)
            
            count_max = slow_max + fast_max

            past_station_base_df.loc[part_time] = [slow_max, fast_max, count_max, slow_station, fast_station]
        
        return past_station_base_df

def __balancing_count(df, total_count, used_count, infra_ration, calibrate, high_percent):
    
    value = df * total_count / used_count * infra_ration * calibrate
    value_max = np.percentile(value, high_percent)
    value_station = total_count * infra_ration
    return value_max, value_station


def balance_forecast_data(future_charge_df, demand_station_count_df, HIGH_PERCENT, SLOW_TO_FAST):
    
    HIGH_PERCENT = HIGH_PERCENT/100

    for column in ['value', 'lower', 'upper']:
        balance_df = future_charge_df[column]/demand_station_count_df[column]
        balance_score = np.mean(balance_df.values[1:] - balance_df.values[:-1])

        columns = [c for c in demand_station_count_df.columns if column in c]
        
        demand_station_count_df[columns] = __adjust_sharply(demand_station_count_df[columns], balance_score, HIGH_PERCENT)
        
        slow, fast = __allot_station(demand_station_count_df[column], column, HIGH_PERCENT, SLOW_TO_FAST)
        
        demand_station_count_df['slow_' + column ] = slow 
        demand_station_count_df['fast_' + column ] = fast
    
    demand_station_count_df[demand_station_count_df < 0] = 0
    
    return demand_station_count_df


def __allot_station(value, column,  HIGH_PERCENT, SLOW_TO_FAST):
    
    if column == "lower":
        value *= (1-HIGH_PERCENT)
    elif column == "upper":
        value *= (2-HIGH_PERCENT)
            
    slow = value*(1-(1/SLOW_TO_FAST))
    fast = value*(1/SLOW_TO_FAST)
    
    return slow, fast
    

def __adjust_sharply(value, balance_score, HIGH_PERCENT):
    if balance_score > (1-HIGH_PERCENT):
        value = value * (1.05-balance_score)
    elif balance_score < -1*(1-HIGH_PERCENT):
        value = value * (0.95+abs(balance_score))
        
    return value
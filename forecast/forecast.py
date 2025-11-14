from logcls.logger import Logger
log = Logger(__name__)

from datacls import base
from datacls.charger import Charger
from datacls.car import Car
from model import model as forecast_model
from parsing import argparse
from utils import io_util
from method import preprocess, output_file

import sys
from datetime import timedelta

import numpy as np
import pandas as pd

pd.set_option('mode.chained_assignment',  None)


def forecast_process(args):
        
    row_data = base.RowData()
    date_data = base.DateData(args=args)
    
    FILE_DATE = date_data.file_date
    OUTPUT_PATH = row_data.output_path
    MOVE_PATH = row_data.move_path
    BASE_OUTPUT_PATH = row_data.base_output_path
    
    for city_name in row_data.city_name:
        
        
        city_name = output_file.get_name(city_name)
        full_name = output_file.get_file_name(row_data.city_num_df, city_name)
        
        base_data = base.BaseData(date_data)
        
        charge = Charger(path= row_data.charger_path, file_name=f"{city_name}.csv")
        
        car = Car(row_data.car_df, base_data.past_df, city_name)
        
        # row데이터 -> 시간 기준 충전량 데이터 변환
        time_chargeing_base_df = preprocess.make_time_base_df(date_data, charge)
        
        # 과거 사용량
        past_station_base_df = preprocess.make_part_station_count(time_chargeing_base_df, charge, row_data, city_name)
    
        # 미래 사용량
        demand_station_count_df = preprocess.predict_data(past_station_base_df, car.df, base_data.future_df, time_chargeing_base_df, row_data)
        
        # TODO 타임 데이터
        io_util.to_csv(df=demand_station_count_df, 
                        path=BASE_OUTPUT_PATH+str(FILE_DATE) +"/count/",
                        file_name=city_name,
                        index=True)
        
        io_util.to_csv(df=past_station_base_df,
                        path=BASE_OUTPUT_PATH+str(FILE_DATE) +"/past/",
                        file_name=city_name,
                        index=True)
        
        # print(demand_station_count_df.columns)
        # demand_station_count_df = demand_station_count_df[['slow_value', 'fast_value', 'slow_lower', 'fast_lower', 'slow_upper', 'fast_upper']]
        # print(past_station_base_df.columns)
        # past_station_base_df = past_station_base_df[['slow', 'fast']]
        # past_station_base_df.columns = ['slow_value', 'fast_value']

        # demand_station_count_df = demand_station_count_df.loc[demand_station_count_df.index.difference(past_station_base_df.index)]

        # concat_df = pd.concat([past_station_base_df, demand_station_count_df], axis=0)
         
        # io_util.to_csv(df=concat_df,
        #                path=BASE_OUTPUT_PATH+str(FILE_DATE) + "/flll/",
        #                file_name=city_name,
        #                index=True)
        
        output_file.output_json(past_station_base_df, demand_station_count_df, row_data.get_total_station_count(city_name), full_name, BASE_OUTPUT_PATH, FILE_DATE)
        
    io_util.output_data_save(OUTPUT_PATH, MOVE_PATH+str(FILE_DATE)+"/", BASE_OUTPUT_PATH+str(FILE_DATE)+"/meta/")
    io_util.find_old_file(BASE_OUTPUT_PATH)
    
    log.INFO(str(city_name) + ": Precoess end")

    
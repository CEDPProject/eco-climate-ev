from logcls.logger import Logger
log = Logger(__name__)

from utils import io_util
from parsing import configparser


import os
from datetime import datetime
from dateutil.relativedelta import relativedelta

import pandas as pd

class RowData:
    
    def __init__(self):
        
        config = configparser.config

        base_path = config["TRAIN_CONFIG"]["PATH"]["DATA_PATH"]
        self.__charger_path = config["TRAIN_CONFIG"]["PATH"]["CHARGER_PATH"]

        file_name_dict = config["TRAIN_CONFIG"]["FILE_NAME"]
        
        self.car_df = io_util.read_csv(base_path, file_name_dict["CAR"])
        self.people_df = io_util.read_csv(base_path, file_name_dict["PEOPLE"])
        self.station_df = io_util.read_csv(base_path, file_name_dict["USED_STATION"])
        self.full_station_df = io_util.read_csv(base_path, file_name_dict["ALL_STATION"])
        self.city_num_df = io_util.read_csv(base_path, file_name_dict['CITY_NUM'])
        self.__station_count_df = self.__make_station_count()
        
        self.__output_path = config["OUTPUT_PATH"]
        self.__move_path = config["MOVE_PATH"]
        self.__base_output_path = config["BASE_OUTPUT_PATH"]
        self.__high_percent = config['TRAIN_CONFIG']['HYPER_PARAMETER']['HIGH_PERCENT']
        self.__slow_to_fast = config['TRAIN_CONFIG']['HYPER_PARAMETER']['SLOW_TO_FAST']
        self.__city_name = io_util.get_file_name(self.__charger_path)
        self.__fast_calibration = 1
        self.__slow_calibration = 2
        
    @property
    def output_path(self):
        return self.__output_path
    
    @property
    def move_path(self):
        return self.__move_path

    @property
    def high_percent(self):
        return self.__high_percent
    
    @property
    def slow_to_fast(self):
        return self.__slow_to_fast
    
    @property
    def city_name(self):
        return self.__city_name
    
    @property
    def charger_path(self):
        return self.__charger_path
    
    @property
    def base_output_path(self):
        return self.__base_output_path
    
    @property
    def slow_calibration(self):
        return self.__slow_calibration
    
    @property
    def fast_calibration(self):
        return self.__fast_calibration
    
    def __make_station_count(self):
        return self.full_station_df[['eng', 'count', 'type']].groupby(['eng', 'type']).sum().reset_index()
    
        
    def get_total_station_count(self, eng):
        return self.__station_count_df[self.__station_count_df['eng'] == eng].sort_values(['type'])['count'].values



class DateData():

    def __init__(self, args: dict):

        log.DEBUG("set data")

        self.__past_date, self.__future_date, self.__file_date = self.__arg(args)
        
    def __arg(self, args):
        
        log.DEBUG("get datetime")
        
        file_date = args['file_name'].replace(".", "_").split("_")[1]

        try:
            train_start = self.__change_timeformat(args['train_start']) + "-01"
            train_end = self.__change_timeformat(args['train_end']) + "-01"
            predict_start = self.__change_timeformat(args['predict_start']) + "-01"
            predict_end = self.__change_timeformat(args['predict_end']) + "-01"

            train_start = datetime.strptime(train_start, "%Y-%m-01")
            train_end = datetime.strptime(train_end, "%Y-%m-01")  + relativedelta(months=1)  - relativedelta(days=1)
            predict_start = datetime.strptime(predict_start, "%Y-%m-01")
            predict_end = datetime.strptime(predict_end, "%Y-%m-01") + relativedelta(months=1) - relativedelta(days=1)

            train_start = train_start.strftime("%Y-%m-01 00:00:00")
            train_end = train_end.strftime("%Y-%m-%d 23:59:59")
            predict_start = predict_start.strftime("%Y-%m-01 00:00:00")
            predict_end = predict_end.strftime("%Y-%m-%d 23:59:59")

        except Exception as e:
            log.EXCEPTION("args is wrong", e)
            
        return [train_start, train_end], [predict_start, predict_end], file_date

    def __change_timeformat(self, string_datetime):
        return "-".join(str(string_datetime).split("-")[:2])


    def __trans_to_date(func):
        def __to_date(self, date_list):
            return pd.date_range(start=date_list[0], end=date_list[1], freq=func())
        return __to_date

    @__trans_to_date
    def date_to_day():
        return 'D'
    
    @__trans_to_date
    def date_to_minute():
        return 'T'
    
    @property    
    def past_date(self):
        return self.__past_date
    
    @property    
    def future_date(self):
        return self.__future_date
    
    @property
    def file_date(self):
        return self.__file_date

class BaseData:
    
    def __init__(self, date_data: DateData):
        self.past_df = pd.DataFrame(index=date_data.date_to_day(date_data.past_date))
        self.future_df = pd.DataFrame(index=date_data.date_to_day(date_data.future_date))
        
        
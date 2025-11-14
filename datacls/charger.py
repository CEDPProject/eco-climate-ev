import pandas as pd

from utils import io_util

from datetime import timedelta


class Charger:
    def __init__(self, path, file_name):
        self.__df = self.__load_data(path, file_name)
        self.__preprocess()
        self.sum_df = self.__set_sum_df()
        self.count_df = self.__set_count_df()
        self.length = len(self.sum_df)
        
    def __load_data(self, path, file_name):
        return pd.read_csv(path+file_name)
    
    def __preprocess(self):
        self.__convert_datetime('start')
        self.__convert_datetime('end')
        self.__drop_little_change()
        self.__df['count'] = 1
        
    def __convert_datetime(self, column_name):
        self.__df[column_name]  = pd.to_datetime(self.__df[column_name])
        
    def __drop_little_change(self):
        self.__df = self.__df[self.__df['end'] - self.__df['start'] > timedelta(minutes=1)]
    
    def __convert_num_time(self, df, column_name):
        return df[column_name].dt.floor('T')
    
    def __set_sum_df(self):
        df = self.__df.copy(deep=True)
        df = df.set_index("start")
        df = df[["b_id", "s_id"]].drop_duplicates()
        df.index = pd.to_datetime(df.reset_index()['start'].dt.strftime("%Y-%m-%d"))
        df['count'] = 1
        df['count'] = df['count'].cumsum()
        
        return df
        
    def __set_count_df(self):
        
        df = self.__df.copy(deep=True)
        df['start'] = self.__convert_num_time(df, 'start')
        df['end'] = self.__convert_num_time(df, 'end')
        return df
    
    def get_infra(self, part_time):
        infra_ration = self.sum_df.loc[self.sum_df.index < part_time]
        
        if len(infra_ration) == 0:
            infra_ration = 0
        else:
            infra_ration = infra_ration.iloc[-1,-1]
        
        
        return infra_ration
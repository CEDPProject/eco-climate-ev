import pandas as pd
from model import model as forecast_model

class Car:
    def __init__(self, df, past_df, name):
 
        car_df = self.__select_name(df, name)
        self.car_df = self.__preprocess(car_df, past_df)
        
    def __select_name(self, df,  name):
        return df[df['eng'] == name][['date', 'count']]
    
    def __preprocess(self, car_df: pd.DataFrame, past_df: pd.DataFrame):
        car_df['date'] = pd.to_datetime(car_df['date'])
        
        # 측정 날짜보다 이전 등록된 차량 수 -> 이후, 합산 해줌
        past_count = car_df[car_df['date'] < past_df.index[0]]['count'].sum()
        
        car_df = car_df.set_index('date')
        car_df = pd.merge(past_df, car_df.groupby(car_df.index).sum(), how='left', right_index=True, left_index=True).fillna(0)
        
        car_df.loc[past_df.index[0]] += past_count
        return car_df.cumsum()
    
    @property
    def df(self):
        return self.car_df
    
    
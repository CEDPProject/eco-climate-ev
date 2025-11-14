import logging
logging.getLogger('prophet').setLevel(logging.CRITICAL)
logging.getLogger("cmdstanpy").disabled=True

from prophet import Prophet
import pandas as pd

class ForecastModel:
    
    daily: int = 90
    weekly: int = 52
    yearly: int = 10
    season: str = "multiplicative"
    columns_name = ['ds', 'y'] 
    
    def __init__(self):
        pass
        
    def set_model(self):
        return Prophet(daily_seasonality=self.daily, weekly_seasonality=self.weekly, yearly_seasonality=self.yearly, seasonality_mode=self.season)
    
    def trans_column_name(self, df):
        assert len(df.columns) < 3
        if isinstance(df.index, pd.core.indexes.datetimes.DatetimeIndex):
            df = df.reset_index()
        else:
            if isinstance(df[df.columns[0]], pd.core.indexes.datetimes.DatetimeIndex):
                pass
            else:
                df = df[[df.columns[1], df.columns[0]]]

        df.columns = self.columns_name[:len(df.columns)]
        return df
    
    def predict_value(self, df, future_date):
        model = self.set_model()
        train_data = self.trans_column_name(df)
        model.fit(train_data)
        predict_data = model.predict(self.trans_column_name(future_date))
        future_value_df = predict_data[['ds', 'yhat', 'yhat_lower', 'yhat_upper']]
        future_value_df.columns = ['date', 'value', 'lower', 'upper']
        future_value_df = future_value_df.set_index('date')
        return future_value_df


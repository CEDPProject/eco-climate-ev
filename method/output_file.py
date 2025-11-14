import pandas as pd
import numpy as np

from utils import io_util

def get_name(city_name):
    return city_name.split(".")[0]

def get_file_name(city_num_df, name):
    return city_num_df[city_num_df['eng'] == name]['num'].values.tolist()[0]

def output_json(past_df, future_df, count, file_name, OUTPUT_PATH, FILE_DATE):
    
    json_data = {}
    
    past_df = past_df.resample("M").mean()
    past_df = past_df[['count']]

    fast_count, slow_count = count
    
    month_df = future_df.resample("M").mean()
    month_df = month_df[['lower', 'upper']]
    month_df = month_df.loc[past_df.index[-1]:]
    month_df = month_df.iloc[1:]
    connect_index = month_df.index[0]
    
    month_df = pd.concat([past_df, month_df])
    
    month_df.loc[connect_index, 'lower'] = month_df.loc[past_df.index[-1], 'count']
    month_df.loc[connect_index, 'upper'] = month_df.loc[past_df.index[-1], 'count']
    month_df = month_df.round(2)
    
    month_df = month_df.fillna("")

    json_data['month'] = np.array(month_df.index.astype("str"), dtype='str').tolist()
    
    count_str = np.array(month_df['count'], dtype='str').tolist()

    json_data['count'] = [t[:t.find(".")+3] for t in count_str]

    lower_str = np.array(month_df['lower'], dtype='str').tolist()
    json_data['month_min'] = [t[:t.find(".")+3] for t in lower_str]
    
    upper_str = np.array(month_df['upper'], dtype='str').tolist()
    json_data['month_max'] = [t[:t.find(".")+3] for t in upper_str]
    
    year_df = future_df.resample("Y").mean()
    year_df = year_df.round(2)
    
    year_df = year_df.loc[year_df.index > past_df.index.max()]
    
    year_df = year_df[['slow_lower', 'slow_upper', 'fast_lower', 'fast_upper']]
    year_df['fast_lower'] = year_df['fast_lower'] - fast_count
    year_df['fast_upper'] = year_df['fast_upper'] - fast_count
    year_df['slow_lower'] = year_df['slow_lower'] - slow_count
    year_df['slow_upper'] = year_df['slow_upper'] - slow_count
    
    year_date = np.array(year_df.index.astype("str"), dtype='str').tolist()
    # year_date = [year_data.split("-")[0] for year_data in year_date]

    json_data['year'] = year_date

    
    year_df = np.where(year_df > 0, year_df, 0)
    
    year_df = year_df.transpose(1,0)
    
    
    for data, name in zip(year_df, ['sc_year_min', 'sc_year_max', 'fc_year_min', 'fc_year_max']):
        string_data = np.array(data, dtype='str').tolist()
        json_data[name] = [t[:t.find(".")+3] for t in string_data]
        
    # output_df = output_df.reset_index()
    # output_df['index'] = output_df['index'].astype("str")
    # output_df = output_df.fillna("")
    # output_df = output_df.astype("str")
    
    
    io_util.to_json(df=json_data,
                    path=OUTPUT_PATH+str(FILE_DATE)+"/meta/",
                    file_name=file_name)
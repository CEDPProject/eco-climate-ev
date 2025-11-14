from logcls.logger import Logger
log = Logger(__name__)

import forecast.forecast as forecast
from parsing import argparse, parsing_code

import sys

#TODO parser 바꿔야함

def process_start():
    
    try:
        log.INFO("Process start")
        
        # args = vars(argparse.Argument(sys.argv).argument)
        
        args = dict()
        args['train_start'] = "2018-01-01"
        args['train_end'] = "2022-12-31"
        args['predict_start'] = "2018-01-01"
        args['predict_end'] = "2027-12-31"
        args['file_name'] = "forecast_20230908174404.json"
        
        forecast.forecast_process(args)
        log.INFO("Suceess")
        
        code = 0
        
    except Exception as e:
        code = 99
        log.MAIN_EXCEPTION("Failed", e)
        
    finally:
        parsing_code.ParsingCode().print(code)
        log.INFO("End Process")

if __name__ == "__main__":
    
    process_start()
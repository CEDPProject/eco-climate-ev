from logcls.logger import Logger
log = Logger(__name__)

import pandas as pd
import json

import os
import shutil

def check_os(path):
    return os.path.exists(path)

def make_dir(path):

    if check_os(path):
        pass
    else:
        os.makedirs(path)

def move_file(path, move_path):
    os.rename(path, move_path)
    
def check_ext(file_name:str, file_type:str = ".csv") -> list:
    """check file extension

    Args:
        file_name (str): file name
        file_type (str, optional): check file extension . Defaults to "csv".

    Returns:
        list: [file_name, file_type]
        
    Description:
        파일에 확장자가 있으면, 분리
        없으면 file_type에 있는 것 사용하여
        file_name와 확장자 분리
        
    """
    if file_type[0] != ".":
        file_type = "." + file_type
    
    
    spot_num = file_name.rfind(".")
    
    if spot_num > -1:
        name = file_name[:spot_num]
        ext = file_name[spot_num:]
        
        if ext != file_type:
            ext = file_type
        
    elif spot_num == -1:
        if file_name[-1] != "\\" and file_name[-1] != "/":
            name_num = file_name.rfind("\\")
            
            if name_num == -1:
                name_num = file_name.rfind("/")
            
            name = file_name[:name_num]
            ext = file_name[name_num:] + file_type
            
        else:
            name = file_name
            ext = "folder"
        
    return name, ext
    
def to_csv(df: pd.DataFrame, path, file_name, index=False):

    file_name, file_ext = check_ext(file_name, file_type='csv')

    make_dir(path)
    
    df.to_csv(f"{path}{file_name}{file_ext}", index=index, encoding="UTF-8")

def read_csv(path, file_name):

    file_name, file_ext = check_ext(file_name)

    return pd.read_csv(f"{path}{file_name}{file_ext}", encoding="UTF-8")

def get_file_name(path):
    return os.listdir(path)
    
def delete(path, file_names):
    
    for file_name in file_names:
        if "." in file_name:
            os.remove(f"{path}{file_name}")
        else:
            shutil.rmtree(f"{path}{file_name}")
            
        log.INFO("Remove ", f"{path}{file_name}")
        
def find_old_file(path):
    
    file_names = get_file_name(path)
    
    if len(file_names) > 3:
        file_names = file_names[:-3]
        delete(path, file_names)

def to_json(df, path, file_name):
    file_name, file_ext = check_ext(file_name, file_type='json')
    
    make_dir(path)
    
    json_data = json.dumps(df)
    
    with open(f"{path}{file_name}{file_ext}", 'w', encoding="UTF-8") as f:
        json.dump(json_data, f)


def output_data_save(OUTPUT_PATH, MOVE_PATH, META_PATH):
    
    make_dir(MOVE_PATH)
    
    is_output_move = False
    is_meta_move = False
    
    try:
        for ori_file_name in get_file_name(OUTPUT_PATH):
            move_file(path=f"{OUTPUT_PATH}{ori_file_name}", move_path=f"{MOVE_PATH}{ori_file_name}")
            is_output_move = True
        
        for ori_file_name in get_file_name(META_PATH):
            move_file(path=f"{META_PATH}{ori_file_name}", move_path=f"{OUTPUT_PATH}{ori_file_name}")
            is_meta_move = True
        
    except Exception as e:
        
        if is_meta_move:
            for ori_file_name in get_file_name(OUTPUT_PATH):
                move_file(path=f"{OUTPUT_PATH}{ori_file_name}", move_path=f"{META_PATH}{ori_file_name}")
        
        if is_meta_move or is_output_move:
            for ori_file_name in get_file_name(MOVE_PATH):
                move_file(path=f"{MOVE_PATH}{ori_file_name}", move_path=f"{OUTPUT_PATH}{ori_file_name}")
            delete(MOVE_PATH)
            
        log.EXCEPTION("Past data don't move", e)
        

def read_file(path:str, file_name:str):
    with open(f"{path}{file_name}", "rb") as f:
        data = f.read()
    f.close()
    
    return data

def read_json(string):
    return json.loads(string)
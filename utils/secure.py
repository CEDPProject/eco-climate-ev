from logcls.logger import Logger
log = Logger(__name__)

import os
import re


class Secure:
    file_ext: list
    filter_mark: re

    def __init__(self):
    
        self.__file_ext = ["csv", "ini", "yaml", "conf", "json", "log", "png", "cpg", "dbf", "prj", "shp", "shx", "py", "vscode"]
        self.__filter_mark = r"[^_\uAC00-\uD7A30-9a-zA-Z\s]"

    def string(self, string, replace="") -> str:
        string = string.replace("-", "")
        string = re.sub(self.__filter_mark, replace, string)
        return string
        
    def file_name(self, string):

        string = self.string(string, ".")
        string_list = string.split(".")

        if len(string_list) < 3:
            if len(string_list) < 2:
                pass
            elif string_list[-1] in self.__file_ext:
                pass
            else:
                log.CRITICAL("File Name is wrong", "file name is ", str(string), "and", str(string_list))
        else:
            log.CRITICAL("File Name is wrong", "file name is ", str(string), " and ", str(string_list))

    def path(self, string):
        file_names = os.listdir(string)
        
        for file_name in file_names:
            self.file_name(file_name) 


def securer(string_list, type_list):
    securer = Secure()

    for string, string_type in zip(string_list, type_list):
        if string_type == "path":
            securer.path(string)

        elif string_type == "file":
            securer.file_name(string)
import configparser
import yaml
import os

class __Parser:
    __parser_config: dict
    __path: str = "./"
    __file_name: str = "module.yaml"
    keys: list
    
    def __init__(self):
        
        self.__path_parsing()
        
        self.__path = self.__path + self.__file_name
        
        file_type = self.__check_file_type(self.__file_name)

        if file_type == "ini" or file_type == "conf":

            config = configparser.ConfigParser()
            self.__ini_read(config)

        elif file_type == "yaml":
            self.__yaml_read()  

    def __ini_read(self, config:configparser.ConfigParser):
        config.read(self.__path)
        self.__parser_config = config
        self.keys = config.sections()
    
    def __yaml_read(self):
        with open(self.__path) as f:
            config = yaml.load(f, Loader=yaml.FullLoader)
        f.close()

        self.__parser_config = config
        self.keys = self.__parser_config.keys()
    
    def __check_file_type(self, file_name:str):
        file_type = file_name.split(".")[-1]

        if file_type == "ini" or file_type == "conf":
            return "config"
        elif file_type == "yaml":
            return "yaml"
    
    def __path_parsing(self):
        this_program_directory = os.path.dirname(os.path.abspath(__file__))
        this_program_directory = "/".join(this_program_directory.replace("\\", "/").split("/")[:-1])
        os.chdir(this_program_directory)
    
    @property
    def parser_config(self):
        return self.__parser_config

config = __Parser().parser_config
    

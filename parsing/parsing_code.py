from utils import io_util

class ParsingCode:
    __path = "./parsing/"
    __file_name = "parsing_code.conf"
    __message_format = "\"code\":\"{code}\", \"message\":\"{message}\""
    
    def __init__(self):
        pass

    def print(self, code):
        
        code = str(code).zfill(2)
        message = self.__get_message(code)
        print("{", self.__message_format.format(code=code, message=message),"}")
    
    def __get_message(self, code):
        return self.__get_json()[code]
        
    def __get_json(self):
        return io_util.read_json(io_util.read_file(self.__path, self.__file_name))
    
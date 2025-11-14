import logging
import logging.config
from parsing import configparser
from datetime import datetime



import os
    
class Logger:
    
    log: logging
    
    def __init__(self, module: str):
        """Logging Class

        Args:
            module (str): module name. Use Logger(__name__) or Logger(Path:string)
            LEVEL (str or int): Logging level. Defaults to log config.
        """
        
        config = configparser.config
        
        self.LOG_ENVIRONMENT = config['ENVIRONMENT']
        self.LOG_CONFIG_PATH = config['LOG']['LOG_CONFIG_PATH']
        self.LOG_PATH = f"{config['LOG']['LOG_PATH']}{self.LOG_ENVIRONMENT}/"

        self.log_setting()
        
        logging.config.fileConfig(self.LOG_CONFIG_PATH, defaults={'LOG_ENVIRONMENT':self.LOG_ENVIRONMENT,'DATE': datetime.now().strftime("%Y-%m-%d")})
        self.log = logging.getLogger(self.LOG_ENVIRONMENT)
        
        self.module = module.replace("_", "").split(".")[-1]
        
        self.__single_message = "{module} - Message : {message}"
        self.__more_message = "{module} - Message : {message} - Sub : {sub}"
        
    def log_setting(self):
        
        # log_path = logging.getLoggerClass().root.handlers[0].baseFilename
        # log_file_name = log_path[log_path.rfind("\\")+1:]
        
        self.__make_log_dir()
        self.__find_old_file()

    def __message_format(func) -> None:
        """Decorator

        Args:
            func (method): call __message
            
        Use:
            log.{LEVEL}({message}, {number}, {sub message}, {sub message}, ..)
        """

        
        def __message(self, *message) -> None:
            """before log message
            
            Args:
                message[0] : message
                message[1:] (list) : message
            """
            
            if len(message) == 0:
                message = self.__single_message.format(module=self.module, message="")  

            elif len(message) == 1:
                message = self.__single_message.format(module=self.module, message=str(message[0]))
                
            else:
                main_message = message[0]
                sub_message = ""
                for sub in message[1:]:
                    sub_message += str(sub) + ", "
                sub_message = sub_message[:-2]
                message = self.__more_message.format(module=self.module, message=main_message, sub=sub_message)

            func(self, message)

        return __message

    @__message_format
    def DEBUG(self, message):
        self.log.debug(message)

    @__message_format
    def INFO(self, message):
        self.log.info(message)
    
    @__message_format
    def WARNING(self, message):
        self.log.warning(message)

    # TODO : shutdown process 정의
    @__message_format
    def ERROR(self, message):
        self.log.error(message)
        raise Exception(message)
        # dao.shutdown_process()
    
    # TODO : shutdown process 정의
    @__message_format
    def EXCEPTION(self, message):
        self.log.exception(message)
        raise Exception(message)
        # dao.shutdown_process()

    # TODO : shutdown process 정의
    @__message_format
    def CRITICAL(self, message):
        self.log.critical(message)
        raise Exception(message)
        # dao.shutdown_process()
        
    @__message_format
    def MAIN_EXCEPTION(self, message):
        self.log.exception(message)
    
        
    def __find_old_file(self):
        
        file_names = os.listdir(self.LOG_PATH)
        
        if len(file_names) > 3:
            file_names = file_names[:-3]
            for file_name in file_names:
                os.remove(f"{self.LOG_PATH}/{file_name}")
                
    def __make_log_dir(self):
        
        if os.path.exists(self.LOG_PATH):
            pass
        else:
            os.makedirs(self.LOG_PATH)
            
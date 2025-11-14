import argparse
from datetime import datetime

class Argument:

    argument: argparse

    def __init__(self, argv):
        argument = argparse.ArgumentParser(argv)
        argument.add_argument("-train_start", help=' : Please set the start datetime (yyyy-mm)')
        argument.add_argument("-train_end", help=' : Please set the end datetime (yyyy-mm)')
        argument.add_argument("-predict_start", help=' : Please set the start datetime (yyyy-mm)')
        argument.add_argument("-predict_end", help=' : Please set the end datetime (yyyy-mm)')
        argument.add_argument("-file_name")
        self.argument = argument.parse_args()
    

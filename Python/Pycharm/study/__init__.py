import sys
sys.path.append('D:/Pycharm')

from study_information.Home_Table import updata
from study_information._初始化_gai import new
from study_information.Home_Table import home
from study_information.appear import appear_
from study_information.input_information import input_score

if __name__ == "__main__":
    updata()
    name = new()
    while True:
        home(name)
        judge = input('你的选择:')
        judge_arg = judge.upper()
        if judge_arg == 'A':
            appear_(name)
        elif judge_arg == "B":
            input_score(name)
        elif judge_arg == 'C':
            ...
        elif judge_arg == 'D':
            ...
        else:
            print('你的输入有误')
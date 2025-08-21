"""
This is a test of the program.
If this will be True
"""

# from 火车票刷票.A12306_new import data_
import 火车票刷票.控制台_12306车票信息
from 火车票刷票.GUI_input import *

if __name__ == '__main__':
    # data = data_[0]['queryLeftNewDTO']
    # print(data)

    input_information = gui_input()  # 在这里通过GUI输入车次信息变量名"information"
    output_information = 控制台_12306车票信息.getlist(input_information)

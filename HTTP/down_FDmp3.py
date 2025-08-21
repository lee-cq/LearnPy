#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : down_FDmp3.py
@Author     : LeeCQ
@Date-Time  : 2020/1/12 1:38

"""

import logging
import sys, os

if not sys.platform.startswith('win'):
    sys.path.append('/py')
else:
    sys.path.append('C:/code/Py')

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(threadName)s: %(thread)d > [%(levelname)s] %(message)s")

# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级
logger.addHandler(consle_handler)  #
if not sys.platform.startswith('win'):
    # 创建日志文件
    file_handler = logging.FileHandler(os.path.join(os.environ['HOME'], 'DFmp3log.log'))
    file_handler.setFormatter(formatter)  # 日志文件的格式
    logger.addHandler(file_handler)

from HTTP.Download_FanDengReader.down import FDDown

if __name__ == '__main__':
    import sys

    if not sys.platform.startswith('win'):
        dir_root = '/uFile/FDReader'
    else:
        dir_root = 'F:/FDReader'
    FDDown(dir_root=dir_root, strict_mode=False, debug_level=2).down_mp3()

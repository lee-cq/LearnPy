#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : game_num.py
@Author     : LeeCQ
@Date-Time  : 2020/1/12 0:51

"""
import sys, logging

logger = logging.getLogger("logger")  # 创建实例
formatter = logging.Formatter("[%(asctime)s] < %(threadName)s: %(thread)d > [%(levelname)s] %(message)s")
# 终端日志
consle_handler = logging.StreamHandler(sys.stdout)
consle_handler.setFormatter(formatter)  # 日志文件的格式
logger.setLevel(logging.DEBUG)  # 设置日志文件等级
logger.addHandler(consle_handler)  #

import json, time

class InitiativeException(Exception): pass
#

def JSON_append(file, data):
    _js = []
    _start = time.time()
    try:
        with open(file, 'r', encoding='utf8') as f:
            _js = json.load(f)
        _js.append(data)
    except FileNotFoundError as e:
        logger.warning(e)
        _js = [data, ]
    except InitiativeException():
        pass
    finally:
        print(type(_js))
        _js = list(set(_js))
        with open(file, 'w', encoding='utf8') as f:
            json.dump(_js, f, ensure_ascii=False)
        logger.info(f'添加JSON时间：{time.time() - _start:.2f}s')


if __name__ == '__main__':
    for n in range(100):
        JSON_append('./test.json', {'a': n})

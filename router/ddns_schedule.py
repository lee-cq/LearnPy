#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : ddns_schedule.py
@Author     : LeeCQ
@Date-Time  : 2020/4/5 13:39
"""
from _ddns import main, logger
from time import time

_start = time()
main()
logger.info(f"运行时间：{time() - _start:.2f}")


def runtime(func, args):
    """运行时间检查"""
    __start = time()
    func(args)
    return time() - __start

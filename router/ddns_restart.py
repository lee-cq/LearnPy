#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : ddns_restart.py
@Author     : LeeCQ
@Date-Time  : 2020/4/5 13:39
"""

from _ddns import main, logger
from time import sleep, gmtime, time

if __name__ == '__main__':
    if gmtime()[4] % 10 <= 8:
        sleep(90)
        _start = time()
        main()
        logger.info(f"运行时间：{time() - _start:.2f}")

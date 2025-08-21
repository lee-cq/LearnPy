#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : ping.py
@Author     : LeeCQ
@Date-Time  : 2020/6/22 17:06
"""

import pathlib
import os


def ping(num=1, wait=1000, target='qq.com'):
    """返回ping结果"""
    __r = os.popen(f"ping -n {num} -w {wait} {target}").read()
    return __r


def file(path='./sup/ping.txt', write=''):
    """文件读写"""
    __file = pathlib.Path(path)
    if write == '':
        _r = __file.open().read()
    else:
        _r = __file.open('w').write(write)
    return _r


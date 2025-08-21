#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : run.py
@Author     : LeeCQ
@Date-Time  : 2020/1/10 21:14

钩子函数 - 程序的入口
"""
from HTTP.Download_FanDengReader.FD_v2 import FanDengReader,FDSQL


if __name__ == '__main__':
    a = FanDengReader(dev=True)
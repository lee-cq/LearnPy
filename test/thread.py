#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : thread.py
@Author     : LeeCQ
@Date-Time  : 2019/12/15 11:45

"""

import threading, time


def fun():
    time.sleep(2)
    print(1+2)


def th():
    threading.Thread(target=fun, name='aa').start()
    a = threading.enumerate()

    print(a)


th()

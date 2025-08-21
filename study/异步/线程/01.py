#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : test01.py
@Author     : LeeCQ
@Date-Time  : 2019/12/11 18:31

"""
import threading, time
import logging

#
# threading.Thread(target=time.sleep, args=(5,), name='as').start()
# a = threading.enumerate()
#
# print(a)

import os

a = r'"C:\Program Files (x86)\WinSCP\WinSCP.exe" /command  "open ftp://leecq%2Fufile-test:Fp1ta0JPi9hFgBtNgd6J2wnS0VLL08IP@box.u-file.cn/" "option batch continue" "option transfer binary" "synchronize remote  C:\Users\LCQ\Desktop\album/  /磁盘备份/Desktop/album/ "'
# a = 'ping qq.com'
os.popen(a).read()

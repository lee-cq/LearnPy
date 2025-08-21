#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : md5.py
@Author     : LeeCQ
@Date-Time  : 2020/4/20 21:16
"""
from hashlib import md5 as _md5
import sys
import time


def md5_all(file):
    """创建一个文件的MD5值， 返回MD5"""
    _m = _md5()
    with open(file, 'rb') as fb:
        while True:
            _data = fb.read(20480)
            if not _data: break
            _m.update(_data)
    return _m.hexdigest()


if __name__ == '__main__':
    try:
        # _file = sys.argv[1]
        # _file = r'C:\Users\LCQ\Desktop\黑群晖\DSM_DS918+_25423.pat'
        _file = r'C:\Users\LCQ\Desktop\DSM_DS918+_25423.pat'
        print(md5_all(_file))
    except:
        print("参数错误！")
        exit(1)

    time.sleep(5)

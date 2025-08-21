#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : test_md5.py
@Author     : LeeCQ
@Date-Time  : 2019/12/7 13:15

"""
import hashlib

def calculate_md5(file_path):
    """创建一个文件的MD5值， 返回MD5"""
    _m = hashlib.md5()
    with open(file_path, 'rb') as fb:
        while True:
            _data = fb.read(20480)
            if not _data: break
            _m.update(_data)
    return _m.hexdigest()

if __name__ == '__main__':
    import os
    os.chdir(r'C:\Users\LCQ\Downloads\Video\lifeAndHeart')
    a = calculate_md5('1.1_大学之“大”，何“大”之有？.mp4')
    a = calculate_md5()
    print(a)
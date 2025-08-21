#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : whole_mp4.py
@Author     : LeeCQ
@Date-Time  : 2019/12/31 22:40

把 文件 合并
"""
import os


def package_to_mp4():
    """把所有的ts文件打包成MP4文件。"""
    os.chdir(r'C:\Users\LCQ\Desktop\index_133')
    with open('../_a.mp4', 'wb') as fw:
        for _ts in os.listdir('.'):
            with open(_ts, 'rb') as fo:
                fw.write(fo.read())


package_to_mp4()

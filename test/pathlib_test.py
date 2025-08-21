#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : pathlib_test.py
@Author     : LeeCQ
@Date-Time  : 2020/3/9 15:12
"""
import pathlib

p = pathlib.Path(r'C:\user')
print('用户目录', p.home())  # 用户目录
print('目录分解', p.parts)  # 分解目录
print('后缀', p.suffix)  # 后缀
print('文件名无后缀', p.stem)
print('文件名有后缀', p.name)
print('父目录', p.parent)
print('删除目录', p.rmdir)  # 函数，方法
print('删除文件', p.unlink)  # 函数，方法
print('把绝对路径转化为URL', p.as_uri)  # 函数, 方法


#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : txtEdit.py
@Author     : LeeCQ
@Date-Time  : 2020/6/10 19:54
"""
import re

import pathlib

txt = pathlib.Path(r'D:\code\Py\_SmallScript\sup\吞噬星空by我吃西红柿.txt')
content = txt.open(encoding='utf8').read()
rep = re.findall('.*(一秒记住【棉花糖小说网www.mianhuatang.la】，为您提供精彩小说阅读。\n*第.*章.*?\n).*', content)
print(rep)
# print(content)

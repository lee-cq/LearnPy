#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : rename_base64
@Author     : LeeCQ
@Date-Time  : 2020/2/9 1:02

"""

import os, base64, hashlib, json

_dir = 'D:/H1/FDReader/mp3'
f = open('./sup/mp3-md5.json', 'r', encoding='utf8')
os.chdir(_dir)
for file, md5 in json.load(f):
    os.rename(md5, file)

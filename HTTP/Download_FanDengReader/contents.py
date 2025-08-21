#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : contents.py
@Author     : LeeCQ
@Date-Time  : 2020/1/9 0:20

一本书的contents => type[1,2,3] <<发现 有时候还要包括思维导图、演讲实录等等。。。

"""
import json


def get_content(text):
    text = json.loads(text)
    with open('演讲实录.html', 'w', encoding='utf8') as f:
        f.write(text['content'])
    with open('11.html', 'w', encoding='utf8') as f:
        f.write(text['articleContent'])
    print(text)


if __name__ == '__main__':
    a = open(r'C:\code\Py\HTTP\Download_FanDengReader\sup\[Manual]幸福的陷阱_演讲实录.json', encoding='utf8').read()
    get_content(a)

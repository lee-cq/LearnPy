#!/usr/bin/python3 
# -*- coding: utf-8 -*-
"""
@File Name  : keyword_yield.py
@Author     : LeeCQ
@Date-Time  : 2020/1/3 19:43

"""
import requests


def fun(cookie=None, header=None):
    page = ''
    with requests.Session() as ss:
        url, data = yield page
        if cookie is not None:
            ss.cookies(cookie)
        if header is not None:
            ss.headers.update()
        while True:
            if data == '':
                ss.get(url, headers={})
            else:
                ss.post(url, data=data)

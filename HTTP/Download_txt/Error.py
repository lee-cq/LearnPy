#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : Error.py
@Author     : LeeCQ
@Date-Time  : 2019/12/13 19:12

"""


class DownloadTXTError(Exception):
    pass


class RetryTimeout(DownloadTXTError):
    pass


class BodyLenError(DownloadTXTError):
    pass

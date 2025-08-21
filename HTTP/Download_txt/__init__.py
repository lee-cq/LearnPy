#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : __init__v2.py
@Author     : LeeCQ
@Date-Time  : 2019/12/13 18:02

"""
from HTTP.Download_txt.txtDown_v1 import DownloadTXT as DownloadTXTv1
from HTTP.Download_txt.txtDown_v2 import DownloadTXT as DownloadTXTv2

down_txt = DownloadTXTv2

__all__ = ['DownloadTXTv1', 'DownloadTXTv2', 'down_txt']


if __name__ == '__main__':
    a = DownloadTXTv1(html_encode='gbk', timeout=30, retry=10)
    a.run('https://www.biqumo.com/8_8497/')

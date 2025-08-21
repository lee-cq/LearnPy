#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : __init__.py
@Author     : LeeCQ
@Date-Time  : 2020/2/8 23:26

"""

from .cowTransfer_v1 import CowTransferDownLink as DownloadLink_1

download_link = DownloadLink_1

__all__ = ['cowTransfer_v1.py', 'detect_onett', 'download_link', 'DownloadLink_1']

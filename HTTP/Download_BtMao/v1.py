#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : v1.py
@Author     : LeeCQ
@Date-Time  : 2020/8/9 19:01
"""
from m3u8down import M3U8
from HTTP.common.request_class import RequestsSession


class BtMao(RequestsSession):
    """."""

    def __init__(self, timeout, retry):
        super().__init__(timeout, retry)

    def

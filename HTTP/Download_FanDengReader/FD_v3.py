#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : FD_v3
@Author     : LeeCQ
@Date-Time  : 2020/3/6 16:46

预计实现：
    购买会员

"""
try:
    from HTTP.Download_FanDengReader.FD_v2 import FanDengReader
except:
    from .FD_v2 import FanDengReader


class FDReader3(FanDengReader):
    """樊登读书第三版"""
    def buy_vip(self):
        """购买VIP"""

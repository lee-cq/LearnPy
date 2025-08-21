#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : lanzou_v2
@Author     : LeeCQ
@Date-Time  : 2020/2/21 1:44

"""
try:
    import lanzou
except Exception:
    import os

    os.popen('pip3 install lanzou-api')

from lanzou.api import LanZouCloud


class Lan(LanZouCloud):
    def __init__(self, user, passwd):
        super().__init__()
        self.login(user, passwd)

    def _upload_a_file(self, file_path, folder_id=-1, call_back=None) -> int:
        pass
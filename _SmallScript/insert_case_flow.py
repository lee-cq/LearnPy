#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : insert_case_flow
@Author     : LeeCQ
@Date-Time  : 2021/1/16 20:00
"""
from sqllib import MySqlAPI
from pathlib import Path
import csv

FILE = Path()


class CaseFlow:
    """插入数据到账目流水"""

    def __init__(self, _csv, ):
        self.sql = MySqlAPI('t.sql.leecq.cn', 10080, 'test', 'test123456', 'test')
        self.F_csv = _csv if isinstance(_csv, Path) else Path(_csv)
        self._data = list(csv.reader(self.F_csv.open('r', encoding='gb2312')))
        print(self._data)
        self.sql.write_rows('INSERT INTO cash_flow (`Time`, `Type`, `Description`, `income_amount`, `Money`) VALUES'
                            ' (%s, %s, %s, %s, %s)', self._data)


CaseFlow('C:/Users/LCQ/Desktop/alipay-20210101-20210116.csv')

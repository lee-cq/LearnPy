#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : _2_readonly.py
@Author     : LeeCQ
@Date-Time  : 2020/12/26 15:24
"""
from openpyxl import open


class Excel:
    """"""

    def __init__(self, file):
        self.excel = open(file)
        self.sheetnames = self.excel.sheetnames
        self.sheet = self.excel[self.sheetnames[0]]

    def change_sheet(self, _name):
        """变更当前的工作表"""
        self.sheet = self.excel[_name]

    def get_sheet_values(self):
        """遍历整表的内容，

            [[每一行的内容, ], [每一行的内容,]]
        """
        return [[_box.value for _box in _row] for _row in self.sheet]


if __name__ == '__main__':
    e = Excel('./sample.xlsx')
    val = e.get_sheet_values()
    print(val)

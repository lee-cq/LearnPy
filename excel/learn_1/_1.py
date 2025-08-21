#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : _1.py
@Author     : LeeCQ
@Date-Time  : 2020/12/22 21:46
"""

from openpyxl import Workbook
import time

book = Workbook()
sheet = book.active

sheet['A1'] = 56
sheet['A2'] = 43

now = time.strftime("%x")
sheet['A3'] = now

book.save("sample.xlsx")
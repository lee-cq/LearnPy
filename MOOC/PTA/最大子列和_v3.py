#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : 最大子列和_v3.py
@Author     : LeeCQ
@Date-Time  : 2020/6/12 11:11
"""

N = int(input())
K = input().split(' ')
K = [int(_i) for _i in K]

MAX, SUM = K[0], 0
for i in K:
    SUM += i
    if MAX < SUM: MAX = SUM
    if SUM < 0: SUM = 0
print(MAX)
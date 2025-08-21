#!/usr/bin/python3
# -*- coding: utf-8 -*-
"""
@File Name  : 最大子列和_v2.py
@Author     : LeeCQ
@Date-Time  : 2020/6/12 11:11
"""

N = int(input())
K = input().split(' ')
K = [int(_i) for _i in K]

MAX, SUM = -1, 0  # 如果MAX小于0 
x, y = 0, 0
flag_max, flag, maybe_first = 0, 0, 0

for i in range(0, N, 1):
    SUM += K[i]
    if MAX < SUM:
        flag_max, MAX, y = 1, SUM, i
        if flag == 0:
            x, flag = maybe_first, 1

    elif SUM < 0:
        SUM = 0
        maybe_first = i + 1
        flag = 0

if flag_max == 0:
    print(0, K[0], K[-1])
else:
    print(MAX, K[x], K[y])
